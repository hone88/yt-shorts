"""32本目「ため息」（20261205）：BGM・効果音。tousan_sound.py と同じ作り。
前半は軽いピアノ、「最初の1回は？」（6場面目）から、やさしいピアノとパッドに切りかえる。心臓の音（どくん）を入れる。
python3 sigh_sound.py taiyou_sound.py <動画長> <S1..S16（場面の開始秒）>"""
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
CLIPS = [4.4, 2.2, 2.3, 2.2, 3.4, 2.7, 2.2, 3.3, 3.0, 3.4, 4.0, 2.3, 3.3]
CUTS = {0: [0.45], 1: [0.4], 3: [0.4], 4: [0.5], 5: [0.5], 7: [0.5], 8: [0.5], 10: [0.45]}


def at(k, f):
    L = E[k] - S[k]
    st = max(1.0, L / CLIPS[k])
    return S[k] + min(L, f * CLIPS[k] * st)


def tone(f0, f1, d, a=0.005, r=0.1):
    n = int(SR * d)
    return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, n)) / SR) * env(n, a, r)


def pop(f=1.0):
    return tone(500 * f, 1100 * f, 0.12, 0.005, 0.08)


def soft_keys(f, d):
    t = t_(d)
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 1.4) * env(len(t), 0.01, 0.4)


def light(buf, t0, t1, gain=1.0):
    """前半：軽いピアノ（F-G-Em-Am、96bpm、ドラムなし）"""
    beat = 60 / 96; bar = 4 * beat
    prog = [[53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62], [57, 60, 64, 67]]
    b = 0
    while t0 + b * bar < t1:
        ts = t0 + b * bar; ch = prog[b % 4]
        put(buf, keys(midi(ch[0] - 12), bar) * 1.1, ts, 0.11 * gain)
        for k in range(8):
            tk = ts + k * beat / 2
            if tk >= t1: break
            put(buf, keys(midi(ch[(k * 2 + b) % 4] + 12), 0.5), tk, 0.06 * gain, pan=-0.3 + 0.08 * k)
        b += 1


def ballad(buf, t0, t1, gain=1.0):
    """後半：やさしいピアノとパッド（C-G-Am-F、70bpm）"""
    beat = 60 / 70; bar = 4 * beat
    prog = [[48, 55, 60, 64], [43, 50, 55, 59], [45, 52, 57, 60], [41, 48, 53, 57]]
    mel = [76, 74, 72, 74, 72, 71, 69, 71, 72, 69, 67, 69, 65, 67, 69, 72]
    b = 0
    while t0 + b * bar < t1:
        ts = t0 + b * bar; ch = prog[b % 4]
        put(buf, pad(midi(ch[0]), bar + 0.8), ts, 0.05 * gain)
        put(buf, pad(midi(ch[2]), bar + 0.8), ts, 0.035 * gain, pan=0.2)
        for k in range(4):
            tk = ts + k * beat
            if tk >= t1: break
            put(buf, soft_keys(midi(ch[k % 4] + 12), beat * 2), tk, 0.07 * gain, pan=-0.2 + 0.1 * k)
        if b >= 1:
            for j in range(2):
                tm = ts + j * 2 * beat
                if tm < t1:
                    put(buf, soft_keys(midi(mel[(b * 2 + j) % 16]), beat * 2.5), tm, 0.06 * gain, pan=0.15)
        b += 1


def lub(at_, g=0.3):
    """どくん（低い2つの音）"""
    put(sfx, tone(70, 45, 0.16, 0.003, 0.12), at_, g)
    put(sfx, tone(60, 40, 0.14, 0.003, 0.1), at_ + 0.22, g * 0.75)




def sigh_s(t0, g=0.25):
    """はぁ（息の音）"""
    x = lp(noise(0.9), 1800) * env(int(SR * 0.9), 0.15, 0.6)
    put(sfx, x, t0, g)
    put(sfx, tone(330, 220, 0.5, 0.02, 0.3), t0 + 0.1, g * 0.25)


light(bgm, 0.0, S[5], 0.55)          # 前半：軽いピアノ（だんだん元気がない）
ballad(bgm, S[7], DUR, 1.0)          # 夕方のグラウンドから、やさしいバラード

for k in range(1, len(S)):
    put(sfx, whoosh(0.4, True), S[k] - 0.4, 0.18)
for k, fr in CUTS.items():
    for f in fr:
        if at(k, f) < E[k] - 0.15:
            put(sfx, whoosh(0.25, True), at(k, f) - 0.2, 0.08)
sigh_s(0.05, 0.3)                                     # 0秒：はぁ
put(sfx, boom(0.4), 0.6, 0.12)
for k in (1, 2, 3):
    sigh_s(at(k, 0.6), 0.28)
put(sfx, boom(0.8), S[4] + 0.1, 0.2)                  # 全部灰色
put(sfx, pop(1.3), S[5] + 0.3, 0.2)                   # あいつ
put(sfx, pop(1.5), S[6] + 0.1, 0.22)                  # 付き合え
put(sfx, sparkle(), S[8] + 0.3, 0.12)                 # 笑った
for i in range(4):
    put(sfx, sparkle(), S[9] + 0.2 + i * 0.6, 0.12)   # 色が戻る
put(sfx, shimmer(1.2, False), at(10, 0.5), 0.12)      # あいつの靴
put(sfx, chime_end(), VID - 0.2, 0.1)

fade = np.ones(N); fo = int(1.5 * SR); fade[-fo:] = np.linspace(1, 0, fo)
bgm *= fade[:, None]; sfx *= fade[:, None]


def write(name, x):
    x = x / max(1.0, np.abs(x).max() * 1.05)
    with wave.open(name, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


write("bgm.wav", bgm); write("sfx.wav", sfx); print("ok", DUR)
