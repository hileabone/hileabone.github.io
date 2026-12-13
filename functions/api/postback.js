export async function onRequestGet() {
    return new Response("Postback API online");
}

export async function onRequestPost({ request, env }) {
    const reply = (text, status = 200) =>
        new Response(text, {
            status,
            headers: { "Content-Type": "text/plain" }
        });

    try {
        if (!env.DB || !env.BITCOTASKS_SECRET_KEY) {
            return reply("Configuration error", 500);
        }

        // BitcoTasks sunucusunu doğrula
        if (request.headers.get("CF-Connecting-IP") !== "45.14.135.48") {
            return reply("Forbidden", 403);
        }

        const form = await request.formData();

        const subId = form.get("subId");
        const transId = form.get("transId");
        const reward = form.get("reward");
        const signature = form.get("signature");
        const status = form.get("status");
        const debug = form.get("debug");

        if (![subId, transId, reward, signature].every(
            v => typeof v === "string" && v.length > 0
        )) {
            return reply("Invalid parameters", 400);
        }

        if (status !== "1" && status !== "2") {
            return reply("Invalid status", 400);
        }

        // Gizli anahtar ve imza kontrolü
        const encoder = new TextEncoder();

        const digest = await crypto.subtle.digest(
            "MD5",
            encoder.encode(
                subId + transId + reward +
                env.BITCOTASKS_SECRET_KEY
            )
        );

        const expected = Array.from(new Uint8Array(digest))
            .map(b => b.toString(16).padStart(2, "0"))
            .join("");

        if (!/^[a-f0-9]{32}$/.test(signature)) {
            return reply("Invalid signature", 403);
        }

        let diff = 0;
        for (let i = 0; i < 32; i++) {
            diff |= expected.charCodeAt(i) ^
                    signature.charCodeAt(i);
        }

        if (diff !== 0) {
            return reply("Invalid signature", 403);
        }

        // Test işlemlerinde gerçek Coin verme
        if (debug === "1") {
            return reply("ok");
        }

        if (debug !== "0") {
            return reply("Invalid debug", 400);
        }

        // Ondalık Coin miktarını tam sayıya çevir
        if (!/^\d+(\.\d{1,2})?$/.test(reward)) {
            return reply("Invalid reward", 400);
        }

        const [whole, fraction = ""] = reward.split(".");
        const units = Number(whole) * 100 +
            Number(fraction.padEnd(2, "0"));

        if (!Number.isSafeInteger(units) || units <= 0) {
            return reply("Invalid reward", 400);
        }

        const db = env.DB;

        // Kullanıcı ID'si birebir eşleşmeli
        const user = await db.prepare(
            "SELECT id FROM users WHERE id = ? COLLATE BINARY"
        ).bind(subId).first();

        if (!user || user.id !== subId) {
            return reply("Unknown user", 404);
        }

        if (status === "1") {
            // Aynı işlem ikinci kez Coin kazandırmaz
            await db.batch([
                db.prepare(`
                    INSERT INTO conversions
                    (trans_id, user_id, reward, status)
                    VALUES (?, ?, ?, 1)
                    ON CONFLICT(trans_id) DO NOTHING
                `).bind(transId, subId, units),

                db.prepare(`
                    UPDATE users
                    SET coins = coins + ?
                    WHERE id = ? COLLATE BINARY
                    AND changes() = 1
                `).bind(units, subId)
            ]);
        } else {
            // İptal edilen ödülü yalnızca bir kez geri al
            await db.batch([
                db.prepare(`
                    UPDATE conversions SET status = 2
                    WHERE trans_id = ?
                    AND user_id = ? COLLATE BINARY
                    AND reward = ?
                    AND status = 1
                `).bind(transId, subId, units),

                db.prepare(`
                    UPDATE users
                    SET coins = coins - ?
                    WHERE id = ? COLLATE BINARY
                    AND changes() = 1
                `).bind(units, subId),

                db.prepare(`
                    INSERT INTO conversions
                    (trans_id, user_id, reward, status)
                    VALUES (?, ?, ?, 2)
                    ON CONFLICT(trans_id) DO NOTHING
                `).bind(transId, subId, units)
            ]);
        }

        const saved = await db.prepare(`
            SELECT user_id, reward FROM conversions
            WHERE trans_id = ?
        `).bind(transId).first();

        if (!saved || saved.user_id !== subId ||
            saved.reward !== units) {
            return reply("Transaction mismatch", 409);
        }

        return reply("ok");

    } catch (error) {
        console.error("Postback processing failed");
        return reply("Server error", 500);
    }
}
