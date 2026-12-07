"""Telifsiz, kodla üretilen özgün fon müziği (120 BPM)."""
import wave
import numpy as np

SR, VURUS = 44100, 0.5


def uret(sure, yol):
    n = int(sure * SR)
    x = np.zeros(n + SR * 3)
    r = np.random.default_rng(7)

    def ekle(t, s):
        i = int(t * SR)
        if i < n:
            x[i:i + len(s)] += s[:len(x) - i]

    def ton(f, d, sonum, harm=4):
        t = np.arange(int(d * SR)) / SR
        s = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.6 for k in range(1, harm + 1))
        return s * np.exp(-t * sonum) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .02)

    t = np.arange(int(.3 * SR)) / SR
    kick = np.sin(2 * np.pi * (48 * t + 5 * (1 - np.exp(-t * 28)))) * np.exp(-t * 11) * np.minimum(1, (.3 - t) / .03)
    h = np.arange(int(.06 * SR)) / SR
    c = np.arange(int(.18 * SR)) / SR
    hat = lambda: np.diff(r.standard_normal(len(h) + 1)) * np.exp(-h * 80)
    clap = lambda: np.diff(r.standard_normal(len(c) + 1)) * np.exp(-c * 24)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    akor = [(57, 60, 64), (53, 57, 60), (60, 64, 67), (55, 59, 62)]  # Am F C G
    for b in range(int(sure / VURUS) + 1):
        z, a = b * VURUS, akor[(b // 4) % 4]
        if b >= 4:
            ekle(z, .75 * kick)
            ekle(z + VURUS / 2, .10 * hat())
            if b % 2:
                ekle(z, .16 * clap())
        for k in (0, .5):
            ekle(z + k * VURUS, .24 * ton(hz(a[0] - 24 + (12 if k else 0)), .24, 5))
        for k in range(4):
            ekle(z + k * VURUS / 4, .075 * ton(hz(a[(b + k) % 3] + 12), .3, 11))
        if b % 4 == 0:
            for m in a:
                ekle(z, .06 * ton(hz(m), 2, .9))
    x = x[:n]
    g = np.arange(n) / SR
    x *= np.minimum(1, g / .3) * np.minimum(1, (sure - g) / 2)
    x = np.tanh(x * 1.2)
    x = (x / np.abs(x).max() * .8 * 32767).astype("<i2")
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
