"""33本目（長編）「いただきます／明かりが消える町」（20261211）：BGM・効果音。sigh_sound.py と同じ作り。
前半は軽いピアノ（だんだん静かに）、病院（9場面目）からやさしいバラード、退院の日（14場面目）から明るく。
python3 itadaki_sound.py taiyou_sound.py <動画長> <S1..S16（場面の開始秒）>"""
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
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import itadaki_voxel as IV
CLIPS = IV.CLIPS
CUTS = {0: [0.5], 1: [0.45], 2: [0.5], 3: [0.45], 4: [0.45], 5: [0.4], 6: [0.5], 7: [0.45], 8: [0.35], 9: [0.5], 10: [0.5], 12: [0.45], 13: [0.5], 14: [0.35], 15: [0.5]}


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




def click(t0, g=0.3):
    """パチン（明かりが消える）"""
    put(sfx, lp(noise(0.05), 6000) * env(int(SR * 0.05), 0.001, 0.04), t0, g)
    put(sfx, tone(1800, 600, 0.06, 0.001, 0.05), t0, g * 0.5)


def on(t0, g=0.2):
    """ぽっ（明かりがつく）"""
    put(sfx, tone(400, 900, 0.18, 0.005, 0.12), t0, g)


def siren(t0, d, g=0.05):
    n = int(SR * d); t = np.arange(n) / SR
    f = 700 + 250 * np.sign(np.sin(2 * np.pi * 0.9 * t))
    put(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.3, 0.8), t0, g, pan=-0.4)


light(bgm, 0.0, S[4], 0.55)
light(bgm, S[4], S[6], 0.3)
ballad(bgm, S[8], S[13], 0.8)
ballad(bgm, S[13], DUR, 1.1)

for k in range(1, len(S)):
    put(sfx, whoosh(0.4, True), S[k] - 0.4, 0.15)
for k, fr in CUTS.items():
    for f in fr:
        if at(k, f) < E[k] - 0.15:
            put(sfx, whoosh(0.25, True), at(k, f) - 0.2, 0.07)
click(0.25, 0.35)                                     # 0秒：パチン
put(sfx, boom(0.4), 0.3, 0.1)
for i in range(3):
    click(at(0, 0.6) + i * 0.5, 0.18)
put(sfx, boom(0.5), S[2] + 0.05, 0.25)                # 壁の大声（どん）
put(sfx, boom(0.5), at(2, 0.22), 0.25)
put(sfx, pop(1.4), at(3, 0.5), 0.16)                  # 2つ？
for k in (4, 5, 7):
    put(sfx, pop(0.8), S[k] + 0.1, 0.12)             # 掲示板
    click(S[k] + 0.4, 0.2)
siren(at(6, 0.4), E[6] - at(6, 0.4), 0.05)
for i in range(4):
    click(at(7, 0.5) + i * 0.3, 0.15)
put(sfx, chime_end(), S[9] + 0.2, 0.06)               # 回想
put(sfx, sparkle(), at(9, 0.5) + 0.2, 0.12)
on(at(12, 0.5), 0.25)
put(sfx, sparkle(), at(12, 0.55), 0.12)
put(sfx, pop(1.6), at(13, 0.6), 0.18)                 # せーの
for i in range(6):
    on(S[14] + 0.1 + i * 0.12, 0.15)
    put(sfx, sparkle(), S[14] + 0.3 + i * 0.4, 0.1)
put(sfx, boom(0.4), S[15] + 0.05, 0.15)
put(sfx, chime_end(), VID - 0.2, 0.1)

fade = np.ones(N); fo = int(1.5 * SR); fade[-fo:] = np.linspace(1, 0, fo)
bgm *= fade[:, None]; sfx *= fade[:, None]


def write(name, x):
    x = x / max(1.0, np.abs(x).max() * 1.05)
    with wave.open(name, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


write("bgm.wav", bgm); write("sfx.wav", sfx); print("ok", DUR)
