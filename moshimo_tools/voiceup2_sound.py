"""31本目 VOICEUP 第2版（20261207）：BGM・効果音。phone_sound.py と同じ作り。0秒に電球の「ポン」。
python3 voiceup2_sound.py taiyou_sound.py <動画長> <S1..S8（場面の開始秒）>"""
import numpy as np, wave, sys
src = open(sys.argv[1], encoding="utf-8").read().split("# ------------------------------------------------------------ compose")[0]
exec(src)

VID = float(sys.argv[2])
S = [float(x) for x in sys.argv[3].split(",")]
E = S[1:] + [VID]
TAIL = 2.6
DUR = VID + TAIL
N = int(SR * DUR)
bgm = np.zeros((N, 2)); sfx = np.zeros((N, 2))
CLIPS = [4.7, 2.7, 1.7, 4.7, 4.1, 4.1, 3.9, 5.3, 5.3, 3.9, 5.8, 5.7, 4.1]
CUTS = {0: [0.5], 3: [0.45], 4: [0.4], 9: [0.5], 10: [0.45]}


def at(k, sec):
    L = E[k] - S[k]
    st = max(1.0, L / CLIPS[k])
    return S[k] + min(L, sec * st)


def tone(f0, f1, d, a=0.005, r=0.1):
    n = int(SR * d)
    return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, n)) / SR) * env(n, a, r)


def pop(f=1.0):
    return tone(500 * f, 1100 * f, 0.12, 0.005, 0.08)


lofi(bgm, 0.0, DUR, 0.9)

for k in range(1, len(S)):
    put(sfx, whoosh(0.4, True), S[k] - 0.4, 0.26)
for k, fr in CUTS.items():
    for f in fr:
        if at(k, f * CLIPS[k]) < E[k] - 0.15:
            put(sfx, whoosh(0.25, True), at(k, f * CLIPS[k]) - 0.2, 0.12)


def sizzle(d):
    x = noise(d)
    x = x - lp(x, 3000)
    n = len(x); x *= env(n, 0.005, 0.3) * (0.7 + 0.3 * np.sin(np.arange(n) / SR * 37))
    return x


put(sfx, pop(1.4), 0.0, 0.3)                                  # 0秒：電球がポン
put(sfx, sparkle(), 0.05, 0.12)
put(sfx, boom(0.3), at(0, 0.3 * CLIPS[0]), 0.2)                # はじけて消える
put(sfx, lp(noise(2.0), 2500) * env(int(SR * 2.0), 0.1, 0.4), S[1], 0.18)   # シャワー
put(sfx, pop(1.3), S[1] + 0.3, 0.2)
put(sfx, pop(1.2), S[2] + 0.2, 0.2)
put(sfx, pop(1.5), at(3, 0.6 * CLIPS[3]), 0.2)
for i in range(5):
    put(sfx, tone(1300, 1300, 0.15, 0.005, 0.1), at(4, 0.05 * CLIPS[4]) + i * 0.22, 0.12)   # 通知の「ピロン」
put(sfx, boom(0.3), at(4, 0.5 * CLIPS[4]), 0.2)
put(sfx, shimmer(1.2, False), S[5] + 0.05, 0.25)               # もしも
put(sfx, tone(880, 880, 0.12), at(6, 0.1 * CLIPS[6]), 0.12)    # マイクの「ピッ」
put(sfx, pop(1.3), at(6, 0.85 * CLIPS[6]), 0.2)
put(sfx, pop(1.5), at(7, 0.75 * CLIPS[7]), 0.22)               # わかる
for i in range(3):
    put(sfx, pop(1.0 + 0.2 * i), at(8, (0.25 + 0.2 * i) * CLIPS[8]), 0.15)
put(sfx, sparkle(), S[9] + 0.3, 0.1)
put(sfx, chime_end(), S[10] + 0.3, 0.12)
for f in (0.2, 0.47, 0.72):
    put(sfx, pop(1.4), at(11, f * CLIPS[11]), 0.2)             # タップ3回
put(sfx, pop(1.4), S[12] + 0.1, 0.25)
put(sfx, chime_end(), VID - 0.2, 0.1)

fade = np.ones(N); fo = int(1.5 * SR); fade[-fo:] = np.linspace(1, 0, fo)
bgm *= fade[:, None]; sfx *= fade[:, None]


def write(name, x):
    x = x / max(1.0, np.abs(x).max() * 1.05)
    with wave.open(name, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


write("bgm.wav", bgm); write("sfx.wav", sfx); print("ok", DUR)
