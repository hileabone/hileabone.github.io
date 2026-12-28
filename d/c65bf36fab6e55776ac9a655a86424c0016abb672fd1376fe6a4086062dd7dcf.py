# Extra1x2 Spor Toto eki. Programin kendi Python 2.3'u ile calisir.
#
# Programin siniflari tanimlandiktan sonra, pencere kurulmadan hemen once
# devreye girer ve yalnizca sunlari degistirir:
#   - liste guncelleme: resmi site (bulten.exe), acilista kendiliginden
#   - "Web'den dogru kolon": resmi sonuclar ve ikramiye tablosu
#   - sans duzenleme: 0, bos ve virgullu giriste takilmama
#   - indirgeme ekraninda kaydedince kolonlarin da kaydolmasi
#   - ilk ekranda kayitli kuponlarin kontrolu: hangi isaretler tuttu
# Lisans denetimine, kolon sayisina ve hesaplara dokunmaz.
#
# Bu dosya programin klasorunde ek\\ek.py olarak durur ve bulten.exe tarafindan
# imzali paketlerle guncellenir.
import os, time, glob, socket, thread, urllib2, traceback, webbrowser
import Tkinter

EK_SURUM = 5
EK_SAYFA = 'https://claude.ai/artifact/JU6ZdDubjMcbpraPne2aBA'

class EkDurum: pass

EK = EkDurum()
EK.kurulu = 0
EK.calisiyor = 0
EK.kuyruk = []
EK.mesaj = u''
EK.oran_dosya = None
EK.oran = 0
EK.oran_bitti = 0
EK.DURUM = 'data\\resmi.txt'
EK.GUNCEL = 'ek\\durum.txt'
EK.guncel_son = 0
EK.yedekten = 0
EK.kapanis = 0
EK.guncel = u''
EK.geometry = Tkinter.Wm.wm_geometry

def ek_geometry(self, newGeometry=None):
    if not EK.kurulu and globals().has_key('TotoApp') and globals().has_key('CalibScreen'):
        EK.kurulu = 1
        try:
            ek_kur()
        except:
            traceback.print_exc()
    return EK.geometry(self, newGeometry)

Tkinter.Wm.wm_geometry = ek_geometry
Tkinter.Wm.geometry = ek_geometry

def ek_kur():
    EK.show_mahzorim = LoadApp.__dict__['show_mahzorim']
    EK.change_mahzor = FormApp.__dict__['change_mahzor']
    EK.redraw = MahzorSelector.__dict__['redraw']
    MahzorSelector.redraw = ek_redraw
    TotoApp.update = ek_acilis
    LoadApp.show_mahzorim = ek_show_mahzorim
    LoadApp.on_update = ek_on_update
    TurChecker.on_www_load = ek_www_load
    FormApp.change_mahzor = ek_change_mahzor
    EK.to_checking_mode = FormApp.__dict__['to_checking_mode']
    FormApp.to_checking_mode = ek_to_checking_mode
    CanvasGame.edit_finish = ek_edit_finish
    EK.save = TotoApp.__dict__['save']
    TotoApp.save = ek_save
    EK.show_options = LoadApp.__dict__['show_options']
    LoadApp.show_options = ek_show_options
    EK.on_option_select = LoadApp.__dict__['on_option_select']
    LoadApp.on_option_select = ek_on_option_select
    EK.view_load = TotoApp.__dict__['view_load']
    TotoApp.view_load = ek_view_load
    socket.setdefaulttimeout(15)

# ---- yardimciyi calistirma

def ek_calistir(bitince):
    # bulten.exe'yi baslatir; bitince bitince((durum, mesaj, dosya) ya da None) cagrilir
    EK.kuyruk.append(bitince)
    if EK.calisiyor:
        return
    EK.calisiyor = 1
    for y in (EK.DURUM, EK.GUNCEL):
        try:
            os.remove(y)
        except OSError:
            pass
    ek_baslat('bulten.exe')

def ek_baslat(ad):
    exe = os.path.join(os.getcwd(), ad)
    try:
        os.spawnl(os.P_NOWAIT, exe, '"%s"' % exe)
        EK.son = time.time() + 60
    except OSError:
        EK.son = 0
    master.after(200, ek_bekle)

def ek_bekle():
    if os.path.isfile(EK.DURUM):
        try:
            l = open(EK.DURUM).read().split('\n')
            d = (l[0].strip(), uniread(l[1].strip()[2:]), l[2].strip())
            EK.kapanis = 0
            if len(l) > 3 and l[3].strip():
                EK.kapanis = float(l[3])
        except:
            d = None
        ek_calisti(d)
    elif time.time() > EK.son:
        # yanit vermeyen yardimci guncellemeyle bozulmus olabilir: onceki kopyasi denenir
        if not EK.yedekten and os.path.isfile('ek\\bulten.onceki.exe'):
            EK.yedekten = 1
            ek_baslat('ek\\bulten.onceki.exe')
        else:
            ek_calisti(None)
    else:
        master.after(200, ek_bekle)

def ek_calisti(d):
    EK.calisiyor = 0
    if d and not EK.guncel_son:
        EK.guncel_son = time.time() + 600
        master.after(1000, ek_guncel_bak)
    k = EK.kuyruk
    EK.kuyruk = []
    for f in k:
        try:
            f(d)
        except:
            traceback.print_exc()

# ---- ilk ekran

def ek_yaz(c):
    # guncelle dugmesinin solu: durum, altinda surum ve indirme sayfasi
    c.delete('ekyazi')
    y = LOADH + 318
    if EK.mesaj:
        t = c.create_text(22, y, text=EK.mesaj, width=185, anchor='nw', font=(FONT, 9, 'bold'), fill='white', tags=('ekyazi',))
        y = c.bbox(t)[3] + 4
    k = ek_kalan()
    if k:
        c.create_text(22, y, text=k, anchor='nw', font=(FONT, 9), fill='white', tags=('ekyazi',))
        y = y + 16
    y = y + 6
    n = u'S\u00fcr\u00fcm %d' % EK_SURUM
    if EK_DOSYA == 'ek.onceki.py':
        n = n + u' (yenisi a\u00e7\u0131lmad\u0131)'
    elif EK.guncel:
        n = n + u', ' + EK.guncel
    c.create_text(22, y, text=n, anchor='nw', font=(FONT, 8), fill='white', tags=('ekyazi',))
    t = c.create_text(22, y + 15, text=u'\u0130ndirme sayfas\u0131', anchor='nw', font=(FONT, 8, 'underline'), fill='white', tags=('ekyazi',))
    c.tag_bind(t, '<1>', ek_sayfa)
    c.tag_bind(t, '<Enter>', lambda e, c=c: c.configure(cursor='hand2'))
    c.tag_bind(t, '<Leave>', lambda e, c=c: c.configure(cursor=''))

def ek_kalan():
    # oyunun kapanmasina kalan sure
    if not EK.kapanis:
        return u''
    k = int((EK.kapanis - time.time()) / 60)
    if k < 0:
        return u'Oyun kapand\u0131.'
    (gun, saat, dk) = (k / 1440, k % 1440 / 60, k % 60)
    if gun:
        return u'%d g\u00fcn %d saat kald\u0131' % (gun, saat)
    if saat:
        return u'%d saat %d dakika kald\u0131' % (saat, dk)
    return u'%d dakika kald\u0131' % dk

def ek_saat():
    ek_mesaj()
    master.after(30000, ek_saat)

def ek_sayfa(*args):
    try:
        webbrowser.open(EK_SAYFA)
    except:
        traceback.print_exc()

def ek_mesaj(m=None):
    if m is not None:
        EK.mesaj = m
    try:
        ek_yaz(GOD.apps[2].canvas)
    except:
        pass

def ek_show_mahzorim(self, *args):
    EK.show_mahzorim(self, *args)
    try:
        ek_yaz(self.canvas)
    except:
        traceback.print_exc()

AYLAR = [u'Ocak', u'\u015eubat', u'Mart', u'Nisan', u'May\u0131s', u'Haziran', u'Temmuz', u'A\u011fustos', u'Eyl\u00fcl', u'Ekim', u'Kas\u0131m', u'Aral\u0131k']

def ek_redraw(self):
    # hafta kutularinda 1229 yerine gun (29), baslikta 12/26 yerine ay adi
    y = []
    for i in range(len(self.nums)):
        n = self.nums[i]
        if len(n) == 4 and n == self.dates[i][2:6]:
            n = str(int(n[2:]))
        y.append(n)
    self.nums = y
    EK.redraw(self)
    for t in self.canvas.find_all():
        if self.canvas.type(t) == 'text' and self.canvas.itemcget(t, 'fill') == 'blue':
            m = self.canvas.itemcget(t, 'text')
            try:
                ay = int(m[:2])
            except ValueError:
                ay = 0
            if 1 <= ay <= 12:
                self.canvas.itemconfigure(t, text=AYLAR[ay - 1])

def ek_acilis(self):
    # acilista sormadan guncelle
    self.nagged = 1
    master.after(1500, ek_saglam)
    master.after(30000, ek_saat)
    ek_mesaj(u'Resm\u00ee siteden bu haftan\u0131n program\u0131 al\u0131n\u0131yor...')
    ek_calistir(lambda d: ek_bitti(d, 0))

def ek_saglam():
    # program saglam acildi: bu surum artik guvenilir (bkz. yukleyici). Onceki
    # surumle acildiysa isaret kalir ki bozuk surum yeniden denenmesin.
    if EK_DOSYA == 'ek.py':
        try:
            os.remove('ek\\deneme')
        except OSError:
            pass
    ek_yenilik()

def ek_on_update(self, myarg=None):
    HELPER.close()
    EK.guncel_son = 0
    ek_mesaj(u'Resm\u00ee siteden al\u0131n\u0131yor...')
    ek_calistir(lambda d: ek_bitti(d, 1))

def ek_bitti(d, elle):
    if d and d[0] == 'TAMAM':
        ek_mesaj(d[1])
        ek_liste_yenile()
        ek_oran_iste(d[2])
        return
    m = u'Resm\u00ee siteden yan\u0131t gelmedi.'
    if d:
        m = d[1]
    ek_mesaj(m + u' Eldeki liste g\u00f6steriliyor.')
    if elle:
        GOD.apps[2].web_update.update_current()

def ek_liste_yenile():
    a = GOD.apps[2]
    if GOD.active_app_num != 2 or a.stage != 'mahzorim' or a.option_selected:
        return
    s = a.file_select
    ad = None
    if s.selected:
        ad = s.options[s.selected]
    a.list_game()
    ek_hafta_sec(a, ad)
    ek_panel(a)

def ek_hafta_sec(a, ad):
    s = a.file_select
    if ad and ad in s.options:
        s.selected = s.options.index(ad)
        for t in s.itemtags:
            if t:
                s.canvas.itemconfigure(t, fill='white')
        s.refresh()
        a.on_preview()

# ---- guncelleme

def ek_guncel_bak():
    # bulten.exe, listeleri getirdikten sonra guncellemeye bakar ve sonucu buraya yazar
    if os.path.isfile(EK.GUNCEL):
        try:
            l = open(EK.GUNCEL).read().split('\n')
        except IOError:
            l = ['']
        r = l[0].strip()
        EK.guncel = {'YOK': u'g\u00fcncel', 'HATA': u'g\u00fcncellemeye bak\u0131lamad\u0131', 'KURULDU': u'yenisi sonraki a\u00e7\u0131l\u0131\u015fta'}.get(r, u'')
        if r == 'KURULDU' and not os.environ.get('EK_YENILENDI') and ek_bosta():
            master.after(1800, ek_yenile, EK.mesaj, EK.guncel)
            EK.guncel = u''
            ek_mesaj(u'Yeni s\u00fcr\u00fcm geldi, program kendini yeniliyor...')
        else:
            ek_mesaj()
    elif time.time() < EK.guncel_son:
        master.after(1000, ek_guncel_bak)

def ek_pencere(yol):
    # programin acik baska bir penceresi (yardim, uyari, soru) var mi
    t = master.tk
    for y in t.splitlist(t.call('winfo', 'children', yol)):
        if str(t.call('winfo', 'class', y)) == 'Toplevel' and int(t.call('winfo', 'viewable', y)):
            return 1
        if ek_pencere(y):
            return 1
    return 0

def ek_bosta():
    # ilk ekranda ve baslanmis bir is yok
    try:
        a = GOD.apps[2]
        return GOD.active_app_num == 2 and a.stage == 'mahzorim' and not a.option_selected and not ek_pencere('.')
    except:
        traceback.print_exc()
        return 0

def ek_yenile(mesaj, guncel):
    # Soru sormadan yenilenir. Kullanici o arada bir ise basladiysa dokunulmaz,
    # yeni surum sonraki acilista kendiliginden devreye girer.
    if ek_bosta():
        exe = os.path.join(os.getcwd(), 'main.exe')
        os.environ['EK_YENILENDI'] = '1'    # yenilenen program bir daha kendini yenilemesin
        try:
            os.spawnl(os.P_NOWAIT, exe, '"%s"' % exe)
            master.destroy()
            return
        except OSError:
            traceback.print_exc()
    EK.guncel = guncel
    ek_mesaj(mesaj)

def ek_yenilik():
    # guncellemeden sonraki ilk acilista bir kez gosterilir
    y = 'ek\\yenilik.txt'
    try:
        f = open(y)
        l = f.read().split('\n')
        f.close()
    except IOError:
        return
    if l[0].strip() != str(EK_SURUM):
        return
    try:
        os.remove(y)
    except OSError:
        return
    w = Tkinter.Toplevel(master, bg='white', bd=2, relief=Tkinter.RAISED)
    w.wm_title(u'Yenilikler')
    try:
        w.wm_iconbitmap(ICONFILE)
    except:
        pass
    Tkinter.Label(w, text=u'S\u00fcr\u00fcm %d kuruldu' % EK_SURUM, font=(FONT, 14, 'bold'), bg='white').pack(padx=26, pady=12, anchor='w')
    for x in uniread(l[1].strip()[2:]).split('\n'):
        Tkinter.Label(w, text=u'\u2022 ' + x, font=(FONT, 10), bg='white', justify='left', wraplength=380, anchor='w').pack(padx=26, pady=3, anchor='w', fill='x')
    Tkinter.Button(w, text=u'Tamam', font=(FONT, 10, 'bold'), width=12, command=w.destroy).pack(pady=16)
    master.after(25000, w.destroy)    # basmak gerekmez, kendisi kapanir
    w.geometry('+%d+%d' % (master.winfo_rootx() + 290, master.winfo_rooty() + 200))
    w.focus_set()

# Yapimcinin sunucusu bu haftanin oranlarini yayimladiysa yuzdeler onlardan
# hesaplanir. Program bu istegi eskiden de her guncellemede yapiyordu.

def ek_oran_iste(dosya):
    y = 'data\\oran_%s.txt' % dosya
    if EK.oran_dosya == dosya or (os.path.isfile(y) and time.time() - os.path.getmtime(y) < 6 * 3600):
        return
    EK.oran_dosya = dosya
    EK.oran = 0
    EK.oran_bitti = 0
    thread.start_new_thread(ek_oran_al, (dosya, y))
    master.after(500, ek_oran_bak)

def ek_oran_al(dosya, y):
    # ayri is parcacigi: burada pencereye dokunulmaz
    try:
        s = urllib2.urlopen(WEBDIRSCRIPT + '?user=%s&language=%s&games=%s&periods=0&license=%s' % (UID, LANGUAGE, ','.join(GAMES_ID), LICENSE)).read().strip()
        if s[:6] == 'FILES=' and dosya in s[6:].split(';'):
            v = urllib2.urlopen(WEBGETSCRIPT + '?MahzorID=%s&lang=%s&lic=%s' % (dosya, LANGUAGE, LICENSE)).read()
            if len(v) > 100 and v[:3].upper() != 'ERR':
                f = open(y, 'wb')
                f.write(v)
                f.close()
                EK.oran = 1
    except:
        pass
    EK.oran_bitti = 1

def ek_oran_bak():
    if not EK.oran_bitti:
        master.after(500, ek_oran_bak)
    elif EK.oran:
        ek_calistir(lambda d: ek_liste_yenile())

# ---- kayitli kuponlar: hangi isaretler tuttu
#
# Yalnizca kullanicinin koydugu isaretler sonuclarla karsilastirilir, kolonlara bakilmaz.

EK_SATIR = 6    # en cok bu kadar kupon gorunur, yenileri once

def ek_isaretler(form):
    # kayitli kupondaki isaretler: ['1', '1X', ...]; okunamiyorsa None
    f = open(form, 'rb')
    v = f.read()[FILENAME_LEN:]
    f.close()
    if v[:1] != '0':
        return None
    d = ENC.new(xorstr(v[1:33], BK), ENC.MODE_PGP).decrypt(v[33:])
    if MD5.new(d[:-16]).digest() != d[-16:]:
        return None
    l = unpack_strs(unpack_strs(d[:-16])[0])[0].split(';')
    if len(l) != 15:
        return None
    return l

def ek_kuponlarim():
    # yeniden eskiye: (ad, isaretler, sonuclar, kupon dosyasi, liste dosyasi)
    l = glob.glob(FORMPATH + 'fn*.frm')
    l.sort()
    l.reverse()
    (bekleyen, sonuclu) = ([], [])
    for form in l[:60]:
        liste = 'data\\france7\\' + os.path.basename(form)[:-5] + '.' + LANGUAGE
        if not os.path.isfile(liste):
            continue
        try:
            g = ek_isaretler(form)
            p = MahzorParser(GetMahData(liste))
            s = p.read_correct()
            if g and len(s) == 15:
                k = (p.title.replace('Spor Toto ', '') + ', ' + FileName(form), g, s, form, liste)
                if s == '?' * 15:
                    bekleyen.append(k)
                else:
                    sonuclu.append(k)
        except:
            traceback.print_exc()
    # bekleyen kuponlar coksa sonuclananlara da yer kalsin
    r = bekleyen[:max(2, EK_SATIR - len(sonuclu))]
    return (r + sonuclu)[:EK_SATIR]

def ek_panel(a):
    c = a.canvas
    c.delete('ekkupon')
    if a.stage != 'mahzorim' or a.option_selected:
        return
    l = ek_kuponlarim()
    if not l:
        return
    (x0, y0, x1) = (432, 338, 778)
    y1 = y0 + 62 + 24 * len(l)
    t = ('ekkupon',)
    # arkadaki resmin yerine duz zemin
    (x, y) = (5, 20 + IMG['TOP_PANEL_BG'].height())
    EK.zemin = ImageTk.PhotoImage(BMPS['APP_BG'].copy().crop((x + x0, y + y0, x + x1 + 1, y + 566)))
    c.create_image(x0, y0, image=EK.zemin, anchor='nw', tags=t)
    r = 11
    c.create_polygon((x0, y0, x0 + r, y0, x0 + r, y0, x1 - r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y0 + r, x1, y1 - r, x1, y1 - r, x1, y1,
        x1 - r, y1, x1 - r, y1, x0 + r, y1, x0 + r, y1, x0, y1, x0, y1 - r, x0, y1 - r, x0, y0 + r, x0, y0 + r), smooth=1, fill='#ebebeb', outline='#9cc45a', tags=t)
    c.create_text(x0 + 14, y0 + 17, text=u'Kuponlar\u0131m', anchor='w', font=(FONT, 11, 'bold'), tags=t)
    for i in range(len(l)):
        ek_satir(c, 'ekk%d' % i, x0, x1, y0 + 43 + 24 * i, l[i])
    c.create_text(x0 + 14, y1 - 14, text=u'Dolu ye\u015fil kare: i\u015faret tuttu. A\u00e7mak i\u00e7in sat\u0131ra bas\u0131n.', anchor='w', font=(FONT, 8), tags=t)

def ek_satir(c, ad, x0, x1, y, k):
    (isim, isaret, sonuc, form, liste) = k
    t = ('ekkupon', ad)
    z = c.create_rectangle(x0 + 6, y - 11, x1 - 6, y + 12, fill='#ebebeb', outline='', tags=t)
    w = c.create_text(x0 + 14, y, text=isim, anchor='w', font=(FONT, 8, 'bold'), tags=t)
    n = len(isim)
    while c.bbox(w)[2] > x0 + 164 and n > 4:
        n = n - 1
        c.itemconfigure(w, text=isim[:n].rstrip(' ,') + u'\u2026')
    (belli, tuttu) = (0, 0)
    for i in range(15):
        (dolgu, cizgi) = ('#cfcfcf', '#cfcfcf')
        if sonuc[i] in ('1', 'X', '2'):
            belli = belli + 1
            (dolgu, cizgi) = ('white', '#cc2229')
            if sonuc[i] in isaret[i]:
                tuttu = tuttu + 1
                (dolgu, cizgi) = ('#2e8b3d', '#2e8b3d')
        x = x0 + 168 + 9 * i
        c.create_rectangle(x, y - 3, x + 6, y + 3, fill=dolgu, outline=cizgi, tags=t)
    m = '-'
    if belli:
        m = '%d/%d' % (tuttu, belli)
    c.create_text(x1 - 11, y, text=m, anchor='e', font=(FONT, 8, 'bold'), tags=t)
    c.tag_bind(ad, '<1>', lambda e, f=form, l=liste: ek_kupon_ac(f, l))
    c.tag_bind(ad, '<Enter>', lambda e, c=c, z=z: (c.itemconfigure(z, fill='white'), c.configure(cursor='hand2')))
    c.tag_bind(ad, '<Leave>', lambda e, c=c, z=z: (c.itemconfigure(z, fill='#ebebeb'), c.configure(cursor='')))

def ek_kupon_ac(form, liste):
    # "Kuponu Kontrol Et" ile ayni yol, haftayi ve kuponu secmeye gerek kalmadan
    a = GOD.apps[2]
    if a.option_selected or not os.path.isfile(form):
        return
    HELPER.close()
    a.canvas.configure(cursor='')
    i = list(GAMES_ID).index('france7')
    if a.gamenum != i:
        a.game_var.set(i)
        a.on_game_select()
    ek_hafta_sec(a, os.path.basename(liste))
    a.mahzor = liste
    a.guess_file = form
    a.guess_desc = FileName(form)
    GOD.reload_mahzor()
    GOD.load(form)
    a.on_back_game()    # ilk ekran geri donuse hazir dursun
    a.chosen_option = 'check'
    a.finish()

def ek_show_options(self, *args):
    EK.show_options(self, *args)
    try:
        ek_panel(self)
    except:
        traceback.print_exc()

def ek_on_option_select(self, event):
    self.canvas.delete('ekkupon')
    EK.on_option_select(self, event)

def ek_view_load(self, *args):
    EK.view_load(self, *args)
    try:
        ek_panel(self.apps[2])
    except:
        traceback.print_exc()

# ---- kupon kontrolu

def ek_para(s):
    # '2152449.98' -> '2.152.449,98 TL'
    (t, k) = s.split('.')
    p = ''
    while len(t) > 3:
        p = '.' + t[-3:] + p
        t = t[:-3]
    return t + p + ',' + k + ' TL'

def ek_change_mahzor(self, mahdata):
    EK.change_mahzor(self, mahdata)
    ek_ikramiye(self, mahdata)

def ek_to_checking_mode(self):
    # kayitli kupon acilinca biten maclarin resmi sonucu kendiliginden isaretlenir
    EK.to_checking_mode(self)
    ek_sonuc_isle(self.checker, MahzorParser(self.mahzor_data).read_correct())

def ek_sonuc_isle(checker, resmi):
    if len(resmi) < NGAMES or resmi.count('?') >= NGAMES:
        return 0
    eski = checker.correct.get()    # elle girilen, resmi sonucu henuz olmayan macta kalir
    yeni = ''
    for i in range(NGAMES):
        if resmi[i] == '?':
            yeni = yeni + eski[i]
        else:
            yeni = yeni + resmi[i]
    if yeni != eski:
        checker.set_correct(yeni)
    return 1

def ek_ikramiye(self, mahdata):
    c = self.canvas
    c.delete('ekodul')
    try:
        l = [x.split('\t') for x in MahzorParser(mahdata).read_prizes().replace('\r', '').split('\n') if x.count('\t') == 2]
    except:
        l = []
    if not l:
        return
    (x, y) = (20, 440)
    c.create_text(x, y, text=u'Resm\u00ee ikramiye (kolon ba\u015f\u0131na)', anchor='nw', font=(FONT, 10, 'bold'), fill='white', tags=('ekodul',))
    for i in range(len(l)):
        (n, t, k) = l[i]
        if k == '0':
            m = u'%s bilen \u00e7\u0131kmad\u0131, devreden %s' % (n, ek_para(t))
        else:
            m = u'%s bilen %s ki\u015fi, %s' % (n, ek_para(k + '.00')[:-6], ek_para(t))
        c.create_text(x, y + 20 + 17 * i, text=m, anchor='nw', font=(FONT, 10), fill='white', tags=('ekodul',))

def ek_www_load(self, *args):
    LOG.slog('UsedDownloadCorrect')
    HELPER.close()
    self.wwwbutton.disable()
    ek_calistir(lambda d, s=self: ek_sonuc(s, d))

def ek_sonuc(self, d):
    self.wwwbutton.enable()
    v = GetMahData(GOD.mahfile)
    if not ek_sonuc_isle(self, MahzorParser(v).read_correct()):
        if d and d[0] == 'TAMAM':
            HELPER.message(u'Bu listenin resm\u00ee\nsonucu hen\u00fcz yok.\nSonu\u00e7lar\u0131 kendin de\ni\u015faretleyebilirsin.')
        else:
            HELPER.message(u'Resm\u00ee siteye\nula\u015f\u0131lamad\u0131.')
        return
    ek_ikramiye(GOD.apps[1], v)

# ---- sans duzenleme

def ek_edit_finish(self, *args):
    v = []
    for x in self.variables:
        try:
            v.append(float(x.get().replace('%', '').replace(',', '.').strip()))
        except ValueError:
            v.append(-1)
    if min(v) < 0 or v[0] + v[1] + v[2] <= 0:
        if self.percentflg:
            HELPER.error(u'Ge\u00e7ersiz giri\u015f\n(y\u00fczde i\u00e7in yaln\u0131zca\nsay\u0131 yaz\u0131n)')
        else:
            HELPER.error(u'Ge\u00e7ersiz giri\u015f\n(oran i\u00e7in yaln\u0131zca\nsay\u0131 yaz\u0131n)')
        self.set(self.gamenum, self.gamestr, self.lines)
        return
    if self.percentflg:
        t = v[0] + v[1] + v[2]
        v = [max(100.0 * x / t, 1.0) for x in v]    # sifir sans hesabi bozar, en az %1
        t = v[0] + v[1] + v[2]
        newline = [t / x for x in v]
    else:
        newline = [max(x, 1.01) for x in v]
        if CNF['Fix Lines']:
            t = 1 / newline[0] + 1 / newline[1] + 1 / newline[2]
            newline = [x * t for x in newline]
    self.editflg = 1
    self.set(self.gamenum, self.gamestr, newline)
    if self.command != None:
        self.command()

# ---- kaydetme

def ek_save(self, filename, description=None):
    # Kolonlar kupona ancak 'Ileri' denince geciyordu; indirgeme ekraninda
    # kaydeden, kolonsuz bir kupon kaydetmis oluyordu.
    try:
        if self.active_app_num == 3 and self.apps[3].get_turim():
            self.reload_turim()
    except:
        traceback.print_exc()
    EK.save(self, filename, description)
