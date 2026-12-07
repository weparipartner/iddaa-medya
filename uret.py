"""Günlük maç analizi: JSON -> özet görsel (PNG) + dikey video (MP4).
Kullanım: python3 uret.py veri.json cikti_klasoru
"""
import json, subprocess, sys, os, tempfile
from PIL import Image, ImageDraw, ImageFont
import muzik

W, H, FPS = 1080, 1920, 30
BG, KART, YAZI, SOLUK = (10, 10, 10), (30, 29, 26), (255, 255, 255), (178, 174, 164)
EV, BER, DEP = (255, 208, 0), (98, 95, 88), (255, 255, 255)
M = 80  # kenar boşluğu


def font(sz, kalin=True):
    f = subprocess.run(["fc-match", "-f", "%{file}", "sans:bold" if kalin else "sans"],
                       capture_output=True, text=True).stdout
    return ImageFont.truetype(f, sz)


_c = {}
def F(sz, kalin=True):
    if (sz, kalin) not in _c:
        _c[sz, kalin] = font(sz, kalin)
    return _c[sz, kalin]


def yuzde(v):
    return "%" + f"{v:.1f}".replace(".", ",")


def sigdir(d, s, sz, gen):
    while d.textlength(s, font=F(sz)) > gen:
        sz -= 2
    return F(sz)


def sar(d, s, f, gen):
    out, cur = [], ""
    for k in s.split():
        t = (cur + " " + k).strip()
        if d.textlength(t, font=f) > gen and cur:
            out.append(cur); cur = k
        else:
            cur = t
    return out + [cur]


def paragraf(d, x, y, s, f, renk, gen, aralik):
    for l in sar(d, s, f, gen):
        d.text((x, y), l, font=f, fill=renk); y += aralik
    return y


def zemin():
    im = Image.new("RGB", (W, H), BG)
    return im, ImageDraw.Draw(im)


def alt(d):
    d.text((W / 2, H - 190), "18+  |  Olasılıktır, kesin sonuç değildir.", font=F(32, False), fill=SOLUK, anchor="mm")


def cubuk(d, x, y, w, h, p, t=1.0):
    cx = x
    for v, r in zip(p, (EV, BER, DEP)):
        seg = w * v / 100 * t
        if seg > 6:
            d.rectangle((cx, y, cx + seg - 4, y + h), fill=r)
        cx += seg


def kapak(veri, t):
    im = Image.new("RGB", (W, H), EV)
    d = ImageDraw.Draw(im)
    d.rectangle((M, 560, M + 220 * t, 576), fill=BG)
    y = 620
    for l in ("Günün", "maç analizi"):
        d.text((M, y), l, font=sigdir(d, l, 150, W - 2 * M), fill=BG); y += 175
    d.text((M, y + 40), veri["tarih"], font=F(50), fill=BG)
    d.text((M, y + 120), f"{len(veri['maclar'])} maç", font=F(50), fill=BG)
    d.text((W / 2, H - 190), "18+  |  Olasılıktır, kesin sonuç değildir.", font=F(32, False), fill=BG, anchor="mm")
    return im


def mac(m, t):
    im, d = zemin()
    d.rectangle((0, 190, W, 300), fill=EV)
    d.text((M, 245), m["lig"], font=F(46), fill=BG, anchor="lm")
    d.text((W - M, 245), m["saat"] + " (TSİ)", font=F(46), fill=BG, anchor="rm")
    d.text((M, 340), m["ev"], font=sigdir(d, m["ev"], 110, W - 2 * M), fill=EV)
    d.text((M, 475), m["dep"], font=sigdir(d, m["dep"], 110, W - 2 * M), fill=YAZI)
    y = 690
    if m.get("p"):
        cubuk(d, M, y, W - 2 * M, 90, m["p"], t)
        y += 125
        kol = (W - 2 * M) / 3
        for i, (ad, v, r) in enumerate(zip((m["ev"], "Beraberlik", m["dep"]), m["p"], (EV, SOLUK, DEP))):
            x, a = ((M, "la"), (W / 2, "ma"), (W - M, "ra"))[i]
            d.text((x, y), yuzde(v * t), font=F(66), fill=r, anchor=a)
            d.text((x, y + 85), ad, font=F(34, False), fill=SOLUK, anchor=a)
        y += 185
    satir = 84
    d.rounded_rectangle((M, y, W - M, y + satir * len(m["satirlar"]) + 40), 24, fill=KART)
    y += 20
    for ad, a, b in m["satirlar"]:
        c = y + satir / 2
        d.text((M + 40, c), a, font=F(46), fill=EV, anchor="lm")
        d.text((W / 2, c), ad, font=F(36, False), fill=SOLUK, anchor="mm")
        d.text((W - M - 40, c), b, font=F(46), fill=DEP, anchor="rm")
        y += satir
    y = paragraf(d, M, y + 70, m["baslik"], F(54), EV, W - 2 * M, 68)
    paragraf(d, M, y + 16, m["yorum"], F(40, False), SOLUK, W - 2 * M, 56)
    alt(d)
    return im


def ozet(veri, t=1.0):
    im, d = zemin()
    d.text((M, 170), "Günün maç analizi", font=F(76), fill=EV)
    d.text((M, 270), veri["tarih"], font=F(40, False), fill=SOLUK)
    y = 370
    for m in veri["maclar"]:
        d.rounded_rectangle((M, y, W - M, y + 265), 24, fill=KART)
        s = f"{m['ev']} - {m['dep']}"
        d.text((M + 36, y + 26), f"{m['lig']}  {m['saat']}", font=F(32, False), fill=SOLUK)
        d.text((M + 36, y + 70), s, font=sigdir(d, s, 52, W - 2 * M - 72), fill=YAZI)
        if m.get("p"):
            cubuk(d, M + 36, y + 150, W - 2 * M - 72, 34, m["p"], t)
            for (x, a), v, r, k in zip(((M + 36, "la"), (W / 2, "ma"), (W - M - 36, "ra")), m["p"], (EV, SOLUK, DEP), ("1", "X", "2")):
                d.text((x, y + 200), f"{k}  {yuzde(v)}", font=F(38), fill=r, anchor=a)
        else:
            d.text((M + 36, y + 165), "Olasılık verisi yok", font=F(38, False), fill=SOLUK)
        y += 290
    d.text((W / 2, y + 30), "1: ev sahibi   X: beraberlik   2: deplasman   Saatler TSİ", font=F(30, False), fill=SOLUK, anchor="mm")
    alt(d)
    return im


def main(yol, klasor):
    veri = json.load(open(yol, encoding="utf-8"))
    for m in veri["maclar"]:
        assert not m.get("p") or abs(sum(m["p"]) - 100) < 0.5, m
    os.makedirs(klasor, exist_ok=True)
    ad = os.path.join(klasor, "mac-analizi-" + os.path.splitext(os.path.basename(yol))[0])
    ozet(veri).save(ad + ".png")
    sahne = [(lambda t: kapak(veri, t), 2.5)]
    sahne += [((lambda t, m=m: mac(m, t)), 7 if m.get("p") else 5) for m in veri["maclar"]]
    sahne += [(lambda t: ozet(veri, t), 6)]
    wav = os.path.join(tempfile.mkdtemp(), "m.wav")
    muzik.uret(sum(int(s * FPS) for _, s in sahne) / FPS, wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                           "-shortest", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-af", "loudnorm=I=-15:TP=-1.5", "-ar", "44100",
                           "-movflags", "+faststart", ad + ".mp4"], stdin=subprocess.PIPE)
    onceki = None
    for ciz, sure in sahne:
        son = ciz(1.0)
        sonb = son.tobytes()
        for i in range(int(sure * FPS)):
            t = min(1, i / 30)
            t = 1 - (1 - t) ** 3
            if i < 30:
                kare = ciz(t)
                if onceki is not None and i < 9:
                    kare = Image.blend(onceki, kare, (i + 1) / 10)
                ff.stdin.write(kare.tobytes())
            else:
                ff.stdin.write(sonb)
        onceki = son
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg hatası")
    print(ad)


if __name__ == "__main__":
    main(*sys.argv[1:3])
