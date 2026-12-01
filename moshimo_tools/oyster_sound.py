"""30本目 牡蠣（20261203）：BGM・効果音。phone_sound.py と同じ作り。0秒に焼ける音（ジュー）。
python3 oyster_sound.py taiyou_sound.py <動画長> <S1..S8（場面の開始秒）>"""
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
CLIPS = [3.7, 4.9, 5.1, 4.4, 5.6, 7.4, 3.2, 7.8, 4.0, 4.7]
CUTS = {0: [0.3], 1: [0.5], 3: [0.5], 4: [0.5], 6: [0.45], 7: [0.55], 8: [0.55], 9: [0.5]}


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


put(sfx, sizzle(1.6), 0.0, 0.35)                              # 0秒：ジュー
put(sfx, boom(0.8), at(0, 0.3 * CLIPS[0]) + 0.1, 0.35)         # 海からザバーン
put(sfx, lp(noise(1.2), 900) * env(int(SR * 1.2), 0.01, 0.8), at(0, 0.3 * CLIPS[0]) + 0.15, 0.3)
put(sfx, pop(0.8), at(1, 0.55 * CLIPS[1]), 0.2)                # バス1台
put(sfx, creak(1.3), S[2] + 0.2, 0.25)                         # クレーン
put(sfx, boom(0.4), at(2, 0.4 * CLIPS[2]), 0.2)                # 100トン
for i in range(6):
    put(sfx, bubble(), S[3] + 0.3 + i * 0.55, 0.15)            # 海の中
put(sfx, lp(noise(1.5), 1500) * env(int(SR * 1.5), 0.2, 0.6), S[4] + 0.3, 0.2)   # お風呂
for i in range(5):
    put(sfx, pop(1.0 + 0.1 * i), at(5, (0.15 + 0.15 * i) * CLIPS[5]), 0.18)       # プール1杯ずつ
put(sfx, pop(0.6), S[6] + 0.3, 0.25)                           # 焼けない
put(sfx, sizzle(1.4), at(8, 0.05 * CLIPS[8]), 0.3)              # 殻ごと焼く
put(sfx, sparkle(), at(8, 0.6 * CLIPS[8]), 0.12)
put(sfx, sizzle(1.0), S[9] + 0.05, 0.25)
put(sfx, boom(0.6), at(9, 0.5 * CLIPS[9]) + 0.1, 0.3)          # もう一度ザバーン（ループ）
put(sfx, chime_end(), VID - 0.2, 0.1)

fade = np.ones(N); fo = int(1.5 * SR); fade[-fo:] = np.linspace(1, 0, fo)
bgm *= fade[:, None]; sfx *= fade[:, None]


def write(name, x):
    x = x / max(1.0, np.abs(x).max() * 1.05)
    with wave.open(name, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


write("bgm.wav", bgm); write("sfx.wav", sfx); print("ok", DUR)
