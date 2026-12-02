"""31本目 VOICEUP（20261207）：BGM・効果音。phone_sound.py と同じ作り。0秒に電球の「ポン」。
python3 voiceup_sound.py taiyou_sound.py <動画長> <S1..S8（場面の開始秒）>"""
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
CLIPS = [3.9, 4.1, 4.0, 4.4, 4.1, 3.3, 4.1, 4.0, 5.4, 3.6, 6.1, 5.7]
CUTS = {0: [0.35], 1: [0.5], 2: [0.35], 7: [0.45], 8: [0.5], 9: [0.5], 10: [0.45]}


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
put(sfx, pop(1.2), at(1, 0.6 * CLIPS[1]), 0.15)
put(sfx, boom(0.3), at(2, 0.2 * CLIPS[2]), 0.2)                # 電球が消える
put(sfx, whoosh(0.6, False), at(2, 0.25 * CLIPS[2]), 0.2)
put(sfx, shimmer(1.2, False), S[3] + 0.05, 0.25)               # もしも
put(sfx, tone(880, 880, 0.12), at(4, 0.1 * CLIPS[4]), 0.12)    # マイクの「ピッ」
put(sfx, tone(660, 660, 0.12), at(4, 0.55 * CLIPS[4]), 0.12)
put(sfx, pop(1.3), at(4, 0.85 * CLIPS[4]), 0.2)                # 投稿
put(sfx, pop(1.5), at(5, 0.75 * CLIPS[5]), 0.22)               # わかる
for i in range(3):
    put(sfx, pop(1.0 + 0.2 * i), at(6, (0.3 + 0.2 * i) * CLIPS[6]), 0.15)  # 返信
put(sfx, sparkle(), S[7] + 0.4, 0.12)                          # 同じ人がほかにも
put(sfx, sparkle(), S[8] + 0.3, 0.1)
put(sfx, lp(noise(0.08), 4000) * env(int(SR * 0.08), 0.001, 0.05), at(9, 0.55 * CLIPS[9]), 0.4)   # パシャ
put(sfx, chime_end(), S[10] + 0.3, 0.12)                       # 本当に作りました
put(sfx, pop(1.4), S[11] + 0.1, 0.25)                          # 電球（ループ）
put(sfx, chime_end(), VID - 0.2, 0.1)

fade = np.ones(N); fo = int(1.5 * SR); fade[-fo:] = np.linspace(1, 0, fo)
bgm *= fade[:, None]; sfx *= fade[:, None]


def write(name, x):
    x = x / max(1.0, np.abs(x).max() * 1.05)
    with wave.open(name, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


write("bgm.wav", bgm); write("sfx.wav", sfx); print("ok", DUR)
