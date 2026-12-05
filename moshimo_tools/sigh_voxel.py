"""32本目「もしも、ため息をつくたびに、色がひとつ消える町だったら？」（台本 20261205）。感動系・1話完結。
12/1 参考動画（ただいまの町）の型：1コマ目でルールの結果を見せる・字幕は短く・1場面に2カット・背景の色ごと場所を変える。
登場人物はオリジナル：僕（白シャツ・紺ズボン）、あいつ（緑のTシャツ・つんつん頭）。
使い方: python3 sigh_voxel.py stills k:t,... out.png / python3 sigh_voxel.py 0,2,4"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voxel import particles, ease, C, f32
import story_voxel as SV
from story_voxel import H_, HEAD, aim, shoot, crowd, FY, P_FRIEND
from kaguya2_voxel import cut, lerp

W, H, FPS = SV.W, SV.H, SV.FPS
LINES = ["このまちでは、ためいきをつくたびに、いろが、ひとつきえる。",
         "かだい、おわらない。はぁ。",
         "バイト、いきたくない。はぁ。",
         "きどく、つかない。はぁ。",
         "きづいたら、ぼくは、ぜんぶ、はいいろだった。",
         "そんなぼくをみて、あいつがいった。",
         "ちょっと、つきあえ。",
         "つれていかれたのは、ゆうがたのグラウンド。",
         "くだらないはなしで、なぜか、わらった。",
         "わらうたびに、いろが、ひとつ、もどってきた。",
         "かえりみち、きづいた。あいつのくつ、はいいろだった。",
         "あしたは、ぼくが、さそおう。",
         "あなたのちかくに、はいいろのひと、いない？"]
_est = [len(s) * 0.135 + 0.3 for s in LINES]
CLIPS = [round(max(2.2, x * 1.05), 1) for x in _est]
SV.CLIPS = CLIPS
P_ME = {"髪": (0.1, 0.08, 0.07), "服": (0.95, 0.55, 0.25), "服2": (0.85, 0.85, 0.88), "下": (0.2, 0.3, 0.7), "靴": (0.9, 0.25, 0.25)}
ORDER = ["靴", "下", "髪", "服"]          # 消えていく順
EVE = (1.12, 0.86, 0.66)
NIGHT = (0.85, 0.85, 1.05)


def gray(P, n):
    """ORDER の先頭から n 個（小数で途中まで）を灰色にする"""
    out = dict(P)
    for i, k in enumerate(ORDER):
        a = float(np.clip(n - i, 0, 1))
        if a > 0:
            c = np.array(P[k]); g = np.full(3, c.mean() * 0.55 + 0.25)
            out[k] = tuple(c * (1 - a) + g * a)
    return out


def me(cx, cz, n=0.0, f=1, face="ふつう", **kw):
    return H_(cx=cx, fy=FY, cz=cz, P=gray(P_ME, n), face=face, f=f, **kw)


def friend(cx, cz, f=-1, face="笑顔", shoes_gray=False, **kw):
    P = dict(P_FRIEND)
    if shoes_gray:
        P["靴"] = (0.45, 0.45, 0.47)
    return H_(cx=cx, fy=FY, cz=cz, P=P, face=face, f=f, spiky=True, **kw)


def sigh(t, head, f=1, n=40):
    """口から白い息がふわっと出る"""
    def fx(img, depth, cam, tgt, fov):
        rg = np.random.default_rng(3)
        ph = np.clip(t * 1.2 - rg.random(n) * 0.3, 0, 1)
        ok = ph > 0
        p = np.stack([head[0] + rg.uniform(-3, 3, n) * (0.5 + ph * 2), head[1] - 5 + ph * 6 + rg.uniform(-1, 1, n), head[2] + f * (5 + ph * 16)], 1)[ok]
        cols = np.tile(C(1.4, 1.4, 1.45), (ok.sum(), 1)) * (1 - ph[ok, None] * 0.8)
        particles(img, depth, cam, tgt, fov, p, cols, 1.2)
    return fx


def sparkle(t, head, n=50):
    """色が戻るときの、色とりどりの粒"""
    def fx(img, depth, cam, tgt, fov):
        rg = np.random.default_rng(4)
        a = rg.uniform(0, 2 * math.pi, n); r = 4 + 14 * min(1, t)
        p = np.stack([head[0] + np.cos(a) * r, head[1] - 14 + rg.uniform(-14, 10, n), head[2] + np.sin(a) * r], 1)
        pal = np.array([C(1.6, 0.6, 0.3), C(0.4, 0.7, 1.6), C(1.6, 1.4, 0.3), C(0.4, 1.4, 0.5), C(1.5, 0.4, 0.9)])
        particles(img, depth, cam, tgt, fov, p, pal[np.arange(n) % 5] * (1.2 - 0.6 * min(1, t)), 1.0)
    return fx


def frame(k, t):
    T = CLIPS[k]; u = t / T
    if k == 0:   # 駅前：はぁ→シャツの色がぬける（結果が先）→ 町を引きで
        h = HEAD(60, FY, 60)
        c_, uu = cut(t, T, [0.45])
        if c_ == 0:
            cam, tgt, fov = aim(h, -1, 26 - 3 * uu, 0.35, 2, 46)
            return shoot("station", cam, tgt, fov, [me(60, 60, n=3 + min(1, uu * 1.6), f=-1, face="ふつう")], t=t, fx=sigh(uu * T * 0.45, h, -1))
        dr, _ = crowd(10, 2, 30, 100, 20, 110, t)
        cam = lerp((60, 70, 0), (60, 58, 14), ease(uu)); tgt = (60, FY + 8, 70)
        return shoot("station", cam, tgt, 56, dr + [me(60, 60, n=4, f=-1)], t=t)
    if k == 1:   # 夜の部屋：課題（くつが灰色に）。机を背に、僕の正面
        h = HEAD(44, FY, 46)
        c_, uu = cut(t, T, [0.4])
        if c_ == 0:
            cam = lerp((30, FY + 30, 8), (34, FY + 28, 14), ease(uu)); tgt = (46, FY + 12, 48)
            return shoot("room1", cam, tgt, 54, [me(44, 46, n=min(1, uu * 2), f=-1)], t=t, grade=NIGHT)
        cam, tgt, fov = aim(h, -1, 22, 0.3, 2, 46)
        return shoot("room1", cam, tgt, fov, [me(44, 46, n=1, f=-1)], t=t, grade=NIGHT, fx=sigh(uu * 1.4, h, -1))
    if k == 2:   # 夕方の電車：バイト（ズボンが灰色に）
        h = HEAD(60, FY, 8, sit=True)
        cam, tgt, fov = aim(h, 1, 26 - 3 * u, 0.6, 4, 52, 0.32)
        return shoot("train", cam, tgt, fov, [me(60, 8, n=1 + min(1, u * 1.5), f=1, sit=True)], t=t, fx=sigh(u * 1.6, h, 1))
    if k == 3:   # 昼の通り：既読つかない（髪が灰色に）
        h = HEAD(60, FY, 60)
        dr, _ = crowd(8, 5, 34, 86, 10, 130, t)
        c_, uu = cut(t, T, [0.4])
        if c_ == 0:
            cam = lerp((60, 70, 0), (60, 60, 14), ease(uu)); tgt = (60, FY + 10, 60)
            return shoot("street", cam, tgt, 54, dr + [me(60, 60, n=2, f=-1, arms="front")], t=t)
        cam, tgt, fov = aim(h, -1, 22, 0.3, 2, 46)
        return shoot("street", cam, tgt, fov, [me(60, 60, n=2 + min(1, uu * 1.5), f=-1, arms="front")], t=t, fx=sigh(uu * 1.4, h, -1))
    if k == 4:   # 夜の通り：全部灰色（色のない画面）
        h = HEAD(60, FY, 60)
        dr, _ = crowd(6, 7, 30, 90, 10, 130, t)
        c_, uu = cut(t, T, [0.5])
        if c_ == 0:
            cam, tgt, fov = aim(h, -1, 20 - 2 * uu, 0.0, 0, 44)
            img = shoot("night", cam, tgt, fov, [me(60, 60, n=4, f=-1)], t=t)
        else:
            cam = lerp((60, 30, 0), (60, 90, 30), ease(uu)); tgt = (60, FY, 70)
            img = shoot("night", cam, tgt, 54, dr + [me(60, 60, n=4, f=-1)], t=t)
        g = img.mean(2, keepdims=True)
        return np.clip(img * 0.35 + g * 0.65, 0, 1)
    if k == 5:   # 駅：あいつが来る（色がまぶしい）
        c_, uu = cut(t, T, [0.5])
        fz = int(90 - 20 * ease(min(1, u * 1.4)))
        ds = [me(48, 60, n=4, f=1), friend(66, fz, f=-1, step=t * 1.5 if u < 0.7 else 0.0)]
        if c_ == 0:
            cam = (57, FY + 44, 14); tgt = (57, FY + 14, 80)
            return shoot("station", cam, tgt, 52, ds, t=t)
        fh = HEAD(66, FY, fz)
        cam, tgt, fov = aim(fh, -1, 26 - 3 * uu, 0.3, 2, 46)
        return shoot("station", cam, tgt, fov, ds, t=t)
    if k == 6:   # ちょっと、付き合え（アップ）
        fh = HEAD(66, FY, 80)
        cam, tgt, fov = aim(fh, -1, 20 - 3 * u, -0.25, 2, 44)
        return shoot("station", cam, tgt, fov, [friend(66, 80, f=-1, face="笑顔", arms="wave")], t=t, sh=0.3 if u < 0.1 else 0.0)
    if k == 7:   # 夕方のグラウンド（だいだい）：二人が走ってくる
        c_, uu = cut(t, T, [0.5])
        z0 = 20 + 18 * t
        ds = [me(60, z0, n=4, f=1, step=t * 1.8), friend(72, z0 + 6, f=1, step=t * 1.8)]
        if c_ == 0:
            cam = lerp((20, 50, 10), (30, 40, 20), ease(uu)); tgt = (66, FY + 14, z0 + 10)
            return shoot("field", cam, tgt, 54, ds, t=t, grade=EVE)
        cam = (24, FY + 28, z0 + 4); tgt = (66, FY + 20, z0 + 3)
        return shoot("field", cam, tgt, 50, ds, t=t, grade=EVE)
    if k == 8:   # 笑った（二人のアップを切りかえ）
        c_, uu = cut(t, T, [0.5])
        mh = HEAD(60, FY, 70); fh = HEAD(74, FY, 70)
        ds = [me(60, 70, n=3.6, f=-1, face="笑顔"), friend(74, 70, f=-1, face="笑顔", arms="up")]
        if c_ == 0:
            cam, tgt, fov = aim(fh, -1, 24, -0.7, 2, 46)
        else:
            cam, tgt, fov = aim(mh, -1, 22, 0.3, 2, 46)
        return shoot("field", cam, tgt, fov, ds, t=t, grade=EVE)
    if k == 9:   # 色が戻る（粒がはじける）
        mh = HEAD(60, FY, 70)
        n = 3.6 - 3.6 * ease(min(1, u * 1.2))
        cam, tgt, fov = aim(mh, -1, 30 - 6 * u, 0.4 - 0.6 * u, 6, 48)
        return shoot("field", cam, tgt, fov, [me(60, 70, n=n, f=-1, face="笑顔")], t=t, grade=EVE, fx=sparkle(u * 1.5, mh))
    if k == 10:  # 帰り道：あいつのくつが灰色（足もとのアップ）
        c_, uu = cut(t, T, [0.45])
        zz = 40 + 4 * t
        ds = [me(56, zz, n=0, f=1, step=t * 1.3), friend(70, zz, f=1, step=t * 1.3, shoes_gray=True)]
        if c_ == 0:
            cam = (63, FY + 30, zz + 40); tgt = (63, FY + 20, zz)
            return shoot("street", cam, tgt, 50, ds, t=t, grade=EVE)
        cam = (72, FY + 14, zz + 30 - 3 * uu); tgt = (70, FY + 3, zz)
        return shoot("street", cam, tgt, 44, ds, t=t, grade=EVE)
    if k == 11:  # 明日は、僕が誘おう（僕のアップ・夕日）
        mh = HEAD(56, FY, 60)
        cam, tgt, fov = aim(mh, -1, 24 - 3 * u, 0.25, 2, 46)
        return shoot("street", cam, tgt, fov, [me(56, 60, n=0, f=-1, face="決意")], t=t, grade=EVE, vign=0.3)
    if k == 12:  # ループ：最初の駅前へ。人ごみの中に灰色の人
        dr, _ = crowd(10, 2, 30, 100, 20, 110, t)
        cam = lerp((60, 58, 14), (60, 70, 0), ease(u)); tgt = (60, FY + 8, 70)
        return shoot("station", cam, tgt, 56, dr + [me(60, 60, n=4, f=-1)], t=t)


def render_clip(k, out):
    n = int(round(CLIPS[k] * FPS))
    tmp = out[:-4] + '.part.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write((np.clip(frame(k, i / FPS), 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
        if i % 30 == 0: print(k, i, flush=True)
    ff.stdin.close()
    if ff.wait() == 0:
        os.replace(tmp, out); print('done', out, flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        ims = []
        for s_ in sys.argv[2].split(','):
            k, t = s_.split(':')
            ims.append(Image.fromarray((np.clip(frame(int(k), float(t)), 0, 1) * 255).astype(np.uint8)).resize((180, 320)))
        cols = min(8, len(ims))
        sheet = Image.new('RGB', (180 * cols, 320 * ((len(ims) + cols - 1) // cols)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % cols) * 180, (i // cols) * 320))
        sheet.save(sys.argv[3])
    else:
        os.makedirs('clips_sigh', exist_ok=True)
        for k in [int(x) for x in sys.argv[1].split(',')]:
            render_clip(k, f'clips_sigh/{k + 1:02d}.mp4')
