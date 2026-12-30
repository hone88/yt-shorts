"""VOICEUP説明リール（説明会リール形式）の音。python3 mix.py → out/VOICEUP_これまでとこれから_v2.mp4
音の決まり：最初の0.5秒でドン／途切れさせない／転換音／明かす前に1秒止めて盛り上げ→ドン／場面でBGMを替える／
終わりは音楽だけ約3秒・最後1.5秒でフェードアウト／声の間はBGMを下げる／-16 LUFS。"""
import json, os, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, f"{HERE}/../loop_drama")
import audio as A

OUT = f"{HERE}/out"
TL = json.load(open(f"{HERE}/timeline.json"))
S = {s["name"]: s for s in TL["scenes"]}
T = lambda i: TL["lines"][i]["t"]
D = lambda i: TL["lines"][i]["d"]
st = lambda n: S[n]["start"]
du = lambda n: S[n]["end"] - S[n]["start"]
total = TL["total"]
FXL = 0.7 * 0.65


def vo(i):
    with wave.open(f"{HERE}/voice/vu2/{i}.wav") as w:
        y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
        sr = w.getframerate()
    if sr != A.SR:
        y = np.interp(np.arange(0, len(y), sr / A.SR), np.arange(len(y)), y)
    return y


TR = lambda v=0.6: A.sfx_transition(v) * 0.6
voice = np.zeros(int(total * A.SR) + A.SR)
fx = np.zeros_like(voice); music = np.zeros_like(voice)
for i in TL["lines"]:
    A.put(voice, vo(i), T(i))
B = lambda sec: A.bgm_morning(sec)
pop = lambda t, v=0.3: A.put(fx, A.sfx_pop(v), t)

A.put(music, A.amb_room(total, 0.05) * 0.6, 0)                       # 下に敷く空気

# 1-2 つかみ：ドン → 暗い持続音、「4件。」でドン
A.put(fx, A.sfx_boom(1.0, 2.6) * 0.8, 0.02)
A.put(music, A.fade(A.bgm_dark(du("hook") + du("doubt") + 0.4) * 0.55, 0.05, 0.4), 0)
A.put(fx, A.sfx_boom(0.8, 2.2), T("01") + D("01") * 0.72)
A.put(fx, TR(0.5), st("doubt") - 0.45)
A.put(fx, A.sfx_heart(0.45), T("02") + D("02") * 0.55)

# 3-5 これまで → お店：明るく
A.put(fx, TR(), st("past") - 0.45)
A.put(music, A.fade(B(st("check") - st("past") + 0.3) * 0.6, 0.4, 0.5), st("past"))
A.put(fx, A.sfx_whoosh(0.5, True, 0.3), T("03") - 0.25)                # スマホが上がる
for t in (T("03") + 0.3, T("03") + D("03") * 0.55, T("04")):
    pop(t)
A.put(fx, TR(), st("ai") - 0.45)
pop(T("05") + D("05") * 0.6, 0.35)
A.put(fx, TR(), st("shop") - 0.45)
A.put(fx, A.sfx_notify(0.35), st("shop") + 0.3)
for t in (T("07") + 0.1, T("07") + D("07") * 0.35, T("07") + D("07") * 0.7):
    pop(t)

# 6 確かめる3つ：秒針 → 1秒止めて盛り上げ →「お金を払う？」でドン
A.put(fx, TR(), st("check") - 0.45)
hit = T("09")
A.put(music, A.fade(A.bgm_tension(hit - st("check") + 0.2) * 0.5, 0.3, 0.3), st("check"))
A.put(fx, A.sfx_stopwatch(hit - st("check") - 1.2, 0.5, 0.14), st("check") + 0.3)
for t in (T("08") + D("08") * 0.3, T("08") + D("08") * 0.66):
    pop(t)
A.put(fx, A.sfx_riser(1.0, 0.5), hit - 1.0)
A.put(fx, A.sfx_boom(1.0, 2.8), hit)
A.put(music, A.fade(A.bgm_heavy(S["check"]["end"] - hit + 0.3) * 0.45, 0.05, 0.4), hit)

# 7 何に払う？：明るく。2,000円でドン、「2月から続ける？」でチャイム
A.put(fx, TR(), st("price") - 0.45)
A.put(music, A.fade(B(du("price") + 0.3) * 0.55, 0.4, 0.5), st("price"))
pop(T("10") + D("10") * 0.4)
A.put(fx, A.sfx_boom(0.8, 2.2), T("10") + D("10") * 0.72)
A.put(fx, A.sfx_ding(0.3), T("10") + D("10") * 0.74)
pop(T("11"))
A.put(fx, A.sfx_ding(0.35), T("11") + D("11") * 0.55)

# 8 含めちゃだめ？：静かに → 「別料金にする」でドン
A.put(fx, TR(), st("why") - 0.45)
A.put(music, A.fade(A.bgm_sparse(max(du("why") + 0.3, 3.6))[:int((du("why") + 0.3) * A.SR)] * 1.05, 0.5, 0.5), st("why"))
A.put(fx, A.sfx_heart(0.4), T("12") - 0.1)
pop(T("13") + 0.1)
pop(T("13") + D("13") * 0.62)
A.put(fx, A.sfx_boom(0.8, 2.2), T("13") + D("13") * 0.7)

# 9 分かること・分からないこと
A.put(fx, TR(), st("gain") - 0.45)
A.put(music, A.fade(B(du("gain") + 0.3) * 0.55, 0.4, 0.5), st("gain"))
for t in (T("14") + D("14") * 0.35, T("14") + D("14") * 0.7):
    A.put(fx, A.sfx_ding(0.25), t)
for t in (T("15") + D("15") * 0.4, T("15") + D("15") * 0.75):
    pop(t, 0.28)
A.put(fx, A.sfx_boom(0.6, 2.0), T("15") + D("15") + 0.15)

# 10-11 階段 → 締め：明るく上がって、音楽だけ約3秒で終わる
A.put(fx, TR(), st("next") - 0.45)
A.put(music, A.fade(A.bgm_morning(total - st("next") + 0.4, bright=True) * 0.7, 0.4, 1.5), st("next"))
for k, t in enumerate((T("17") - 0.2, T("17") + D("17") * 0.22, T("17") + D("17") * 0.42, T("17") + D("17") * 0.62)):
    pop(t, 0.3 + 0.05 * k)
A.put(fx, TR(), st("end") - 0.45)
A.put(fx, A.sfx_boom(1.0, 2.8), T("18") + D("18") * 0.5)
A.put(fx, A.sfx_chime_end(), T("18") + D("18") + 0.25)

music = A.duck(music, voice, 0.6)
mix = (voice + fx * 0.8 * FXL + music * 0.9)[:int(total * A.SR)]
fo = int(1.5 * A.SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix /= np.abs(mix).max() / 0.95
p = f"{OUT}/mix.wav"
with wave.open(p, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(A.SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
final = f"{OUT}/VOICEUP_これまでとこれから_v2.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/video.mp4", "-i", p, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", "loudnorm=I=-16:TP=-1.5,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-shortest", final], check=True)
print("ok", total)
