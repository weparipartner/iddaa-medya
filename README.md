# iddaa-medya

Günlük maç analizinden sarı-siyah özet görsel (PNG) ve müzikli dikey video (MP4) üretir.

    python3 uret.py veri/2026-12-07.json cikti

Gerekenler: Python 3, Pillow, NumPy, ffmpeg, fontconfig.

- `veri/`: günün maçları. `p` alanı ev sahibi, beraberlik, deplasman yüzdeleridir; veri yoksa `p` yazılmaz.
- `cikti/`: hazır görsel ve videolar.
- Müzik `muzik.py` ile üretilir, hazır kayıt kullanılmaz.

18+. İçerik yalnızca analizdir; olasılıklar kesin sonuç değildir.
