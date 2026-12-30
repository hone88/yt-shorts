"""VOICEUP説明リールの音。python3 mix_vu.py → out_vu/VOICEUP_これまでとこれから.mp4
音の決まり（注意点.md）：最初の0.5秒でドン／音を途切れさせない／転換音は共通／明かす前は1秒止めて盛り上げ→ドン／
場面でBGMを替える／終わりは音楽だけ約3秒、最後1.5秒でフェードアウト／声の間はBGMを下げる／-16 LUFS。
転換音・環境音は6割、効果音は7割×0.65（第8話以降と同じ）。"""
import os, subprocess, wave
import numpy as np
import audio as A
import vu as V

OUT = V.OUT
FX_LEVEL = 0.7 * 0.65


def TR(*a):
    return A.sfx_transition(*a) * 0.6


def AMB(sec, vol=0.05):
    return A.amb_room(sec, vol) * 0.6


def sparse(sec):
    return A.bgm_sparse(max(sec, 3.6))[:int(sec * A.SR)]


SH = V.SH
total = sum(s.dur for s in SH)
S = {s.name: s for s in SH}
voice = np.zeros(int(total * A.SR) + A.SR)
fx = np.zeros_like(voice)
music = np.zeros_like(voice)
for s in SH:
    for (t0, sid) in s.lines:
        A.put(voice, V.vo(sid), s.start + t0)
co, ti, pa, sh, wh, wo, ga, nx, en = (S[k] for k in ("cold", "title", "past", "shop", "why", "worry", "gain", "next", "end"))
at = V.at

# 下に敷く空気（最初から最後まで）
A.put(music, AMB(total, 0.05), 0)

# 冒頭：ドン＋暗い持続音「自分以外の声、4件。」
A.put(fx, A.sfx_boom(1.0, 2.6) * 0.8, 0.02)
A.put(music, A.fade(A.bgm_dark(co.dur + 0.4) * 0.55, 0.05, 0.4), 0)
A.put(fx, A.sfx_heart(0.45), co.start + at(co, "01") + V.L("01") - 0.3)

# タイトル：転換音のドン
A.put(fx, TR(0.8), ti.start - 0.45)
A.put(music, A.fade(A.bgm_tension(ti.dur + 0.3) * 0.45, 0.1, 0.4), ti.start)

# STEP1 これまで：明るめ。年表が出るたびにポン、「マッチングは、まだ早い」でドン
A.put(fx, TR(0.6), pa.start - 0.45)
A.put(music, A.fade(A.bgm_morning(pa.dur + sh.dur + 0.4) * 0.6, 0.4, 0.6), pa.start)
for t0 in (0.3, at(pa, "03") + 1.2, at(pa, "04")):
    A.put(fx, A.sfx_pop(0.32), pa.start + t0)
A.put(fx, A.sfx_boom(0.8, 2.2), pa.start + at(pa, "05"))

# STEP2 お店：明るい。QRを読むときに通知音
A.put(fx, TR(0.6), sh.start - 0.45)
A.put(fx, A.sfx_notify(0.35), sh.start + 1.3)
A.put(fx, A.sfx_pop(0.3), sh.start + at(sh, "07"))

# STEP3 確かめる3つ：秒針で緊張 →「お金を払うか」の前に1秒止めて盛り上げ → ドン
A.put(fx, TR(0.6), wh.start - 0.45)
A.put(music, A.fade(A.bgm_tension(wh.hit + 0.2) * 0.5, 0.3, 0.3), wh.start)
A.put(fx, A.sfx_stopwatch(wh.hit - 0.6, 0.5, 0.14), wh.start + 0.3)
for t0 in (at(wh, "09"), at(wh, "09") + V.L("09") * 0.5):
    A.put(fx, A.sfx_pop(0.3), wh.start + t0)
A.put(fx, A.sfx_riser(1.0, 0.5), wh.start + wh.hit - 1.0)
A.put(fx, A.sfx_boom(1.0, 2.8), wh.start + wh.hit)
A.put(music, A.fade(A.bgm_heavy(wh.dur - wh.hit + 0.3) * 0.45, 0.05, 0.4), wh.start + wh.hit)

# STEP4 2つの不安：静かに
A.put(fx, TR(0.6), wo.start - 0.45)
A.put(music, A.fade(sparse(wo.dur + 0.3) * 1.05, 0.6, 0.6), wo.start)
for sid in ("11", "13"):
    A.put(fx, A.sfx_heart(0.4), wo.start + at(wo, sid) - 0.15)
for sid in ("12", "14"):
    A.put(fx, A.sfx_pop(0.3), wo.start + at(wo, sid))

# STEP5 得られるもの・得られないもの：明るく
A.put(fx, TR(0.6), ga.start - 0.45)
A.put(music, A.fade(A.bgm_morning(ga.dur + 0.3) * 0.6, 0.4, 0.6), ga.start)
for t0 in (at(ga, "15") + 0.3, at(ga, "15") + V.L("15") * 0.6, at(ga, "15") + V.L("15") + 0.1):
    A.put(fx, A.sfx_ding(0.25), ga.start + t0)
for t0 in (at(ga, "16") + 0.3, at(ga, "16") + V.L("16") * 0.7):
    A.put(fx, A.sfx_pop(0.3), ga.start + t0)
A.put(fx, A.sfx_boom(0.7, 2.0), ga.start + at(ga, "17") + 0.4)

# STEP6 階段：明るく上がっていく
A.put(fx, TR(0.6), nx.start - 0.45)
A.put(music, A.fade(A.bgm_morning(nx.dur + en.dur + 0.4, bright=True) * 0.7, 0.4, 1.5), nx.start)
A.put(fx, A.sfx_pop(0.3), nx.start + 0.3)
for k in range(1, 4):
    A.put(fx, A.sfx_pop(0.3 + 0.05 * k), nx.start + at(nx, "19") + (k - 1) * V.L("19") / 3)

# 終わり：「小さく試して、大きく叶える。」→ ドン → 音楽だけで約3秒、最後1.5秒でフェードアウト
A.put(fx, TR(0.6), en.start - 0.45)
A.put(fx, A.sfx_boom(1.0, 2.8), en.start + en.hit)
A.put(fx, A.sfx_chime_end(), en.start + en.hit + 0.6)

music = A.duck(music, voice, 0.6)
mix = voice * 1.0 + fx * 0.8 * FX_LEVEL + music * 0.9
mix = mix[:int(total * A.SR)]
n = len(mix)
fo = int(1.5 * A.SR)
mix[n - fo:] *= np.linspace(1, 0, fo)
mix /= np.abs(mix).max() / 0.95
p = f"{OUT}/mix.wav"
with wave.open(p, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(A.SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
final = f"{OUT}/VOICEUP_これまでとこれから.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/video.mp4", "-i", p, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", "loudnorm=I=-16:TP=-1.5,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-shortest", final + ".part.mp4"], check=True)
os.replace(final + ".part.mp4", final)
print("ok", round(total, 2))
