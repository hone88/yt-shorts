"""31本目「もしも、ふと思いついた『欲しい』を声で残せたら？」（台本 20261207）。PR回：VOICEUP（ゆうきが作ったWebサービス）。
ブリーフ https://claude.ai/artifact/RnbvcvD1Gh44DFsL2KEF4j を最近の反省に合わせて書き直し：
- 1コマ目から動く：電球が光っている→スマホの光で消える（結果を先に見せる）
- 背景の色ごと場所を変える：夜の部屋（だいだい）→猫のアップ→スマホの青→緑のマイク→部屋→昼のキャンパス→夕方の電車→昼の通り→工房（白）→部屋→夜の机→部屋（ループ）
- 画面収録（assets/voiceup/01〜04）は、見出しと字幕のあいだ（830〜1290px）に1:1でパネルとしてはめ込む
場面8〜9は想像。登場人物：僕（白シャツ・紺ズボン）、猫（オリジナル・茶トラ）。
使い方: python3 voiceup_voxel.py stills k:t,... out.png / python3 voiceup_voxel.py 0,2,4"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voxel import Scene, particles, ease, C, f32
import story_voxel as SV
from story_voxel import H_, HEAD, aim, shoot, crowd, FY, sky_day, font, P_FRIEND
from elevator_voxel import put
from kaguya2_voxel import cut, lerp

W, H, FPS = SV.W, SV.H, SV.FPS
LINES = ["スマホをさわってないときほど、アイデアってうかぶ。",
         "このしゅんかんのねこをとれる、ちいさいカメラがほしい。",
         "とおもったのに、スマホをひらいたら、もうわすれてる。",
         "もしも、おもいついたしゅんかんに、はなすだけでのこせたら？",
         "マイクをおしてはなすと、もじになって、とうこうできる。",
         "しらないだれかが、わかる、をおしてくれた。",
         "へんしんは、わたしも、アイデア、つかいたい、のみっつ。",
         "じつは、ちいさいカメラがほしいひとは、ほかにもいた。",
         "もしもつかいたいひとがあつまったら、つくれるひとに、とどくかもしれない。",
         "あのいっしゅんのひらめきが、かたちになるかも。",
         "これ、このどうがをつくっている、だいがくせいが、ほんとうにつくった、サービスです。",
         "あなたの、ほしいは、なに？プロフのハイライト、ボイスアップから、ひらけるよ。"]
_est = [len(s) * 0.135 + 0.3 for s in LINES]
CLIPS = [round(x * 1.05, 1) for x in _est]
SV.CLIPS = CLIPS
P_STU = {"髪": (0.1, 0.08, 0.07), "服": (0.95, 0.95, 0.95), "服2": (0.85, 0.85, 0.88), "下": (0.14, 0.17, 0.3), "靴": (0.3, 0.2, 0.14)}
NIGHT = (1.12, 0.9, 0.72)       # 夜の部屋（電球色）
COOL = (0.75, 0.85, 1.15)
BRIGHT = 1.3
EVE = (1.1, 0.85, 0.68)
GREEN = (0.2, 0.62, 0.36)
ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'channels', 'moshimo', 'assets', 'voiceup')
PY0, PY1 = 830, 1290            # パネルを置く高さ


def me(cx, cz, f=1, face="ふつう", fy=FY, **kw):
    return H_(cx=cx, fy=fy, cz=cz, P=P_STU, face=face, f=f, **kw)


# ---------------------------------------------------------------- 小物
def cat(x, y, z, f=1, t=0.0):
    """茶トラの猫（すわり）。f=+1 で +z 向き"""
    def d(c, m):
        O, O2, Wt = (0.9, 0.55, 0.2), (0.7, 0.38, 0.12), (0.97, 0.95, 0.9)
        put(c, m, x - 3, x + 3, y, y + 6, z - 4, z + 4, O, 1, 0.04)                 # 体
        for zz in range(z - 3, z + 4, 2):
            put(c, m, x - 3, x + 3, y + 3, y + 4, zz, zz + 1, O2, 1, 0.0)            # しま
        hz = z + 3 * f
        put(c, m, x - 3, x + 3, y + 6, y + 11, hz - 2, hz + 3, O, 1, 0.03)         # 頭
        put(c, m, x - 3, x - 1, y + 11, y + 13, hz, hz + 1, O2, 1, 0.0)            # 耳
        put(c, m, x + 1, x + 3, y + 11, y + 13, hz, hz + 1, O2, 1, 0.0)
        fz = hz + 3 if f > 0 else hz - 3
        put(c, m, x - 2, x + 2, y + 6, y + 8, min(fz, fz - f), max(fz, fz - f) + 1, Wt, 1, 0.0)   # 口もと
        for ex in (x - 2, x + 1):
            put(c, m, ex, ex + 1, y + 9, y + 10, fz if f > 0 else fz - 1, (fz if f > 0 else fz - 1) + 1, (0.1, 0.25, 0.1), 1, 0.0)
        sw = int(round(2 * math.sin(t * 3)))
        tz = z - 4 * f
        put(c, m, x + 2, x + 3, y + 1, y + 9, tz - 1 + sw, tz + sw, O, 1, 0.03)     # しっぽ
    return d


def bulb(x, y, z, s=1.0):
    """頭の上の電球。s=0 で消える"""
    def d(c, m):
        if s <= 0.05:
            return
        r = 3.5 * s
        X, Y, Z = np.meshgrid(np.arange(int(x - 5), int(x + 6)), np.arange(int(y - 3), int(y + 9)), np.arange(int(z - 5), int(z + 6)), indexing="ij")
        b = (X - x) ** 2 + (Y - (y + 4)) ** 2 + (Z - z) ** 2 < r * r
        nx, ny, nz = m.shape
        ok = (X >= 0) & (X < nx) & (Y >= 0) & (Y < ny) & (Z >= 0) & (Z < nz) & b
        c[X[ok], Y[ok], Z[ok]] = C(2.2, 1.9, 0.6); m[X[ok], Y[ok], Z[ok]] = 4
        if s > 0.6:
            put(c, m, x - 1, x + 2, y - 1, y + 1, z - 1, z + 2, (0.6, 0.6, 0.62), 1, 0.0)
    return d


def phone_in_hand(x, y, z, on=True):
    def d(c, m):
        put(c, m, x - 2, x + 2, y, y + 6, z, z + 1, (0.12, 0.12, 0.14), 1, 0.0)
        if on:
            put(c, m, x - 1, x + 1, y + 1, y + 5, z - 1 if z > 0 else z, z, (1.0, 1.4, 2.0), 4, 0.0)
    return d


def mic(x, y, z, s=1.0):
    """大きな緑のマイクボタン（円盤＋白いマイク）"""
    def d(c, m):
        R = 14 * s
        X, Y = np.meshgrid(np.arange(int(x - R - 1), int(x + R + 2)), np.arange(int(y - R - 1), int(y + R + 2)), indexing="ij")
        disk = (X - x) ** 2 + (Y - y) ** 2 < R * R
        nx, ny, nz = m.shape
        ok = disk & (X >= 0) & (X < nx) & (Y >= 0) & (Y < ny)
        for zz in range(int(z), int(z + 3)):
            c[X[ok], Y[ok], zz] = C(*GREEN); m[X[ok], Y[ok], zz] = 1
        w = max(1, int(4 * s))
        put(c, m, x - w, x + w, y - 1 * s, y + 8 * s, z - 1, z, (0.98, 0.98, 0.98), 1, 0.0)
        put(c, m, x - 2 * w, x + 2 * w, y - 5 * s, y - 4 * s, z - 1, z, (0.98, 0.98, 0.98), 1, 0.0)
        put(c, m, x - 1, x + 1, y - 8 * s, y - 4 * s, z - 1, z, (0.98, 0.98, 0.98), 1, 0.0)
    return d


def heart_particles(t, x, y, z, n=40):
    def fx(img, depth, cam, tgt, fov):
        rg = np.random.default_rng(5)
        ph = (rg.random(n) + t * 0.35) % 1
        p = np.stack([x + rg.uniform(-30, 30, n), y + ph * 40, z + rg.uniform(-20, 20, n)], 1)
        particles(img, depth, cam, tgt, fov, p, np.tile(C(1.6, 0.35, 0.5), (n, 1)), 1.2)
    return fx


def sparks(t, x, y, z, n=50):
    """電球がはじけて消える粒"""
    def fx(img, depth, cam, tgt, fov):
        rg = np.random.default_rng(6)
        a = rg.uniform(0, 2 * math.pi, n); b = rg.uniform(-0.5, 1, n)
        tt = min(t, 1.0)
        p = np.stack([x + np.cos(a) * 14 * tt, y + 4 + b * 12 * tt, z + np.sin(a) * 14 * tt], 1)
        particles(img, depth, cam, tgt, fov, p, np.tile(C(2.0, 1.7, 0.6), (n, 1)) * (1 - tt), 0.8)
    return fx


# ---------------------------------------------------------------- セット
def build_void():
    """「もしも」の場面：緑がかった明るい空間"""
    S = Scene(80, 80, 80)
    c, m = S.col, S.mat
    put(c, m, 0, 80, 0, 2, 0, 80, (0.85, 0.95, 0.88), 1, 0.03)
    S.base_c, S.base_m = c.copy(), m.copy()
    S.sun = np.array([0.2, 0.8, -0.5]); S.sun /= np.linalg.norm(S.sun)
    S.sunc = C(1.0, 1.0, 1.0); S.amb = C(0.75, 0.8, 0.78); S.lights = []
    S.hor = C(0.75, 0.95, 0.8); S.top = C(0.25, 0.6, 0.4); S.fog0, S.fogk = 100, 200; S.sundisk = 0.0
    return S


def build_workshop():
    """工房：白い作業台と棚（想像の場面）"""
    S = Scene(90, 60, 90)
    c, m = S.col, S.mat
    put(c, m, 0, 90, 0, FY, 0, 90, (0.55, 0.57, 0.6), 1, 0.04)
    put(c, m, 0, 90, FY, 58, 84, 86, (0.9, 0.9, 0.92), 1, 0.02)
    for y in (FY + 16, FY + 30, FY + 44):                                         # 棚
        put(c, m, 6, 84, y, y + 2, 76, 84, (0.6, 0.45, 0.3), 1, 0.03)
        for x in range(8, 82, 7):
            put(c, m, x, x + 5, y + 2, y + 6, 78, 83, [(0.85, 0.3, 0.3), (0.3, 0.5, 0.85), (0.95, 0.8, 0.3), (0.3, 0.7, 0.4)][(x // 7) % 4], 1, 0.05)
    put(c, m, 20, 70, FY + 14, FY + 16, 40, 56, (0.95, 0.95, 0.96), 1, 0.02)     # 作業台
    for x in (21, 68):
        for z in (41, 54):
            put(c, m, x, x + 1, FY, FY + 14, z, z + 1, (0.4, 0.4, 0.42), 1, 0.0)
    put(c, m, 40, 50, FY + 30, FY + 31, 40, 56, (1.8, 1.8, 1.7), 4, 0.0)         # 照明
    S.base_c, S.base_m = c.copy(), m.copy()
    S.sun = None; S.amb = C(0.85, 0.86, 0.9); S.lights = [((45, 40, 48), (0.8, 0.8, 0.75), 60)]
    S.hor = C(0.9, 0.92, 0.95); S.top = C(0.8, 0.85, 0.9); S.fog0, S.fogk = 300, 500
    return S


SV.SETS.update({"void": build_void, "workshop": build_workshop})

BEDX, BEDZ, BEDY = 18, 60, FY + 10     # ベッドの上
CATX, CATZ = 12, 58


def bedroom(t, cam, tgt, fov, extra=(), bulb_s=0.0, phone=False, face="ふつう", grade=NIGHT, fx=None, vign=0.4, cat_f=1):
    h = HEAD(BEDX + 4, BEDY, BEDZ, sit=True)
    ds = [me(BEDX + 4, BEDZ, f=-1, face=face, fy=BEDY, sit=True, arms="front" if phone else "down"), cat(CATX, BEDY, CATZ - 8, f=-1, t=t)]
    if bulb_s > 0:
        ds.append(bulb(h[0], h[1] + 4, h[2], bulb_s))
    if phone:
        ds.append(phone_in_hand(BEDX + 4, BEDY + 13, BEDZ - 12))
    g = tuple(x * BRIGHT for x in grade)          # 12/2 ゆうき「全体的に暗い」→ 明るく
    return shoot("room1", cam, tgt, fov, ds + list(extra), t=t, grade=g, fx=fx, vign=vign * 0.3)


# ---------------------------------------------------------------- 画面収録のパネル
_cache = {}


def _nframes(name):
    key = ('n', name)
    if key not in _cache:
        p = os.path.join(ASSET, name)
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
        _cache[key] = int(d * 30) - 1
    return _cache[key]


def _frame(name, i):
    key = (name, i)
    if key not in _cache:
        if len(_cache) > 40:
            for k_ in [k_ for k_ in _cache if k_[0] != 'n'][:20]:
                del _cache[k_]
        p = os.path.join(ASSET, name)
        out = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{i / 30:.3f}', '-i', p, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        _cache[key] = np.frombuffer(out, np.uint8).reshape(1920, 1080, 3)
    return _cache[key]


def panel(img, name, src_t, cy, ch=613, a=1.0, label=None):
    """画面収録 name の src_t 秒のコマを、たて cy を中心に高さ ch だけ切り出し、830〜1290px に入れる"""
    i = int(np.clip(round(src_t * 30), 0, _nframes(name)))
    fr = _frame(name, i)
    y0 = int(np.clip(cy - ch / 2, 0, 1920 - ch))
    crop = Image.fromarray(fr[y0:y0 + ch])
    ph = PY1 - PY0
    pw = int(1080 * ph / ch)
    pw = min(pw, 1000)
    crop = crop.resize((pw, int(ch * pw / 1080)), Image.LANCZOS)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    x0 = (W - pw) // 2; yy = PY0 + (ph - crop.height) // 2
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.rounded_rectangle([x0 - 14, yy - 14 + 10, x0 + pw + 14, yy + crop.height + 14 + 10], radius=42, fill=(0, 0, 0, int(110 * a)))
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    im = Image.alpha_composite(im, sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0 - 14, yy - 14, x0 + pw + 14, yy + crop.height + 14], radius=40, fill=(25, 27, 32, int(255 * a)))
    mask = Image.new("L", crop.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, crop.width, crop.height], radius=28, fill=int(255 * a))
    im.paste(crop, (x0, yy), mask)
    return np.asarray(im.convert("RGB")).astype(f32) / 255


def url_corner(img, a=1.0):
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    s = "hone88.github.io/voiceup"
    f = font(34); bb = d.textbbox((0, 0), s, font=f)
    x1, y1 = W - 40, PY1 - 10
    d.rounded_rectangle([x1 - (bb[2] - bb[0]) - 36, y1 - 58, x1, y1], radius=24, fill=(15, 23, 42, int(200 * a)))
    d.text((x1 - 18, y1 - 29), s, font=f, fill=(140, 230, 170, int(255 * a)), anchor="rm")
    return np.asarray(Image.alpha_composite(im, lay).convert("RGB")).astype(f32) / 255


def keys(pts, t):
    """[(t, v), ...] を直線でつなぐ"""
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ease(np.clip((t - t0) / max(1e-3, t1 - t0), 0, 1))
    return pts[-1][1]


# ---------------------------------------------------------------- 場面
def frame(k, t):
    T = CLIPS[k]; u = t / T
    h = HEAD(BEDX + 4, BEDY, BEDZ, sit=True)
    if k == 0:   # 光る電球（アップ）→ 引いて、夜の部屋のベッドに僕と猫
        c_, uu = cut(t, T, [0.35])
        if c_ == 0:
            cam, tgt, fov = aim(h, -1, 24 - 3 * uu, 0.35, 6, 44)
            return bedroom(t, cam, (tgt[0], tgt[1] + 6, tgt[2]), fov, bulb_s=0.6 + 0.4 * math.sin(t * 9) ** 2, face="笑顔")
        cam = lerp((50, 40, 10), (44, 34, 18), ease(uu)); tgt = (16, FY + 14, 56)
        return bedroom(t, cam, tgt, 52, bulb_s=1.0, face="笑顔")
    if k == 1:   # 猫のアップ → 僕の顔（電球）
        c_, uu = cut(t, T, [0.5])
        if c_ == 0:
            ch = (CATX, BEDY + 8, CATZ - 5)
            cam = lerp((CATX + 4, BEDY + 12, CATZ - 30), (CATX + 2, BEDY + 10, CATZ - 22), ease(uu))
            return bedroom(t, cam, ch, 44, bulb_s=1.0)
        cam, tgt, fov = aim(h, -1, 28 - 3 * uu, -0.4, 4, 46)
        return bedroom(t, cam, tgt, fov, bulb_s=1.0, face="笑顔")
    if k == 2:   # スマホを出す → 電球がはじけて消える（青い光）
        c_, uu = cut(t, T, [0.35])
        if c_ == 0:
            cam, tgt, fov = aim(h, -1, 18, 0.2, 2, 46)
            return bedroom(t, cam, tgt, fov, bulb_s=1.0 - uu, phone=True, grade=(0.95, 0.95, 1.1), fx=sparks(uu * 0.8, h[0], h[1] + 4, h[2]))
        cam, tgt, fov = aim(h, -1, 22 - 2 * uu, 0.0, 0, 44)
        return bedroom(t, cam, tgt, fov, phone=True, face="驚き", grade=COOL, vign=0.6)
    if k == 3:   # もしも：緑の空間に、大きなマイクが現れる（白い光がひろがる）
        s = ease(min(1, u * 1.8))
        cam = lerp((40, 30, -30), (40, 34, -14), ease(u)); tgt = (40, 30, 40)
        img = shoot("void", cam, tgt, 50, [mic(40, 30, 40, 0.3 + 0.9 * s)], t=t)
        fl = max(0.0, 1 - u * 5)
        return np.clip(img + fl * 0.8, 0, 1)
    if k == 4:   # 01：マイクで話す → 文字になる → 投稿
        cam, tgt, fov = aim(h, -1, 30 - 4 * u, 0.5, 6, 50)
        img = bedroom(t, cam, tgt, fov, phone=True, face="笑顔", grade=NIGHT, vign=0.5)
        st = 1.0 + u * 8.4
        cy = keys([(1.0, 830), (5.2, 830), (5.8, 1250), (6.8, 1250), (7.3, 1170), (9.4, 1170)], st)
        return panel(img, "01_post.mp4", st, cy)
    if k == 5:   # 02：昼のキャンパス（運動場）を歩く僕＋「わかる」
        dr, _ = crowd(6, 9, 20, 120, 20, 120, t)
        cam = lerp((40, 40, 0), (50, 36, 10), ease(u)); tgt = (70, FY + 18, 60)
        img = shoot("field", cam, tgt, 54, dr + [me(70, 50 + 5 * t, f=1, step=t * 1.4)], t=t, fx=heart_particles(t, 70, FY + 30, 60))
        st = 2.0 + u * 5.6
        return panel(img, "02_wakaru.mp4", st, 1590)
    if k == 6:   # 03：夕方の電車で返信を読む
        sh_ = HEAD(60, FY, 8, sit=True)
        cam, tgt, fov = aim(sh_, 1, 26 - 3 * u, 0.6, 4, 52, 0.32)
        img = shoot("train", cam, tgt, fov, [me(60, 8, f=1, sit=True, arms="front", face="笑顔")], t=t)
        st = 1.5 + u * 7.2
        cy = keys([(1.5, 560), (4.5, 760), (8.7, 1120)], st)
        return panel(img, "03_thread.mp4", st, cy)
    if k == 7:   # 実は：昼の通り。別の人の頭にも同じ電球
        c_, uu = cut(t, T, [0.45])
        dr, _ = crowd(8, 3, 34, 86, 10, 130, t)
        oh = HEAD(48, FY, 70)
        ds = dr + [H_(cx=48, fy=FY, cz=70, P=P_FRIEND, f=-1, face="笑顔"), bulb(oh[0], oh[1] + 4, oh[2], 1.0)]
        if c_ == 0:
            cam = lerp((60, 70, 0), (60, 58, 14), ease(uu)); tgt = (55, FY + 10, 70)
            return shoot("street", cam, tgt, 54, ds, t=t)
        ds2 = [H_(cx=48, fy=FY, cz=70, P=P_FRIEND, f=-1, face="笑顔"), bulb(oh[0], oh[1] + 4, oh[2], 1.0)]
        cam = (52 + 3 * uu, oh[1] + 2, 40 - 2 * uu); tgt = (48, oh[1] - 2, 70)
        return shoot("street", cam, tgt, 46, ds2, t=t)
    if k == 8:   # 想像：工房で、小さいカメラを作る人（ハートが集まる）
        c_, uu = cut(t, T, [0.5])
        fh = HEAD(45, FY, 60)
        def cam_part(c, m):
            put(c, m, 42, 46, FY + 16, FY + 19, 46, 49, (0.15, 0.15, 0.18), 1, 0.0)
            put(c, m, 43, 45, FY + 17, FY + 18, 45, 46, (0.4, 0.7, 1.2), 4, 0.0)
        ds = [H_(cx=45, fy=FY, cz=60, P=P_FRIEND, f=-1, face="決意", arms="front"), cam_part]
        if c_ == 0:
            cam = lerp((80, 44, 10), (72, 40, 18), ease(uu)); tgt = (45, FY + 18, 52)
            return shoot("workshop", cam, tgt, 50, ds, t=t, fx=heart_particles(t, 45, FY + 26, 52, 30))
        cam = (45 + 4 * uu, FY + 24, 34); tgt = (44, FY + 17, 47)
        return shoot("workshop", cam, tgt, 40, ds, t=t)
    if k == 9:   # 想像：ストラップの小さいカメラで猫を撮る（パシャ）
        c_, uu = cut(t, T, [0.5])
        def strap(c, m):
            put(c, m, BEDX + 3, BEDX + 5, BEDY + 14, BEDY + 22, BEDZ - 4, BEDZ - 3, (0.85, 0.3, 0.3), 1, 0.0)
            put(c, m, BEDX + 2, BEDX + 6, BEDY + 11, BEDY + 14, BEDZ - 5, BEDZ - 3, (0.15, 0.15, 0.18), 1, 0.0)
            put(c, m, BEDX + 3, BEDX + 5, BEDY + 12, BEDY + 13, BEDZ - 6, BEDZ - 5, (0.4, 0.7, 1.2), 4, 0.0)
        flash = max(0.0, 1 - abs(uu - 0.55) * 8) if c_ == 1 else 0.0
        if c_ == 0:
            cam = lerp((44, 34, 22), (40, 30, 28), ease(uu)); tgt = (16, BEDY + 6, 54)
            img = bedroom(t, cam, tgt, 50, extra=[strap], face="笑顔", grade=(1.05, 0.98, 0.9))
        else:
            cam = (CATX + 4, BEDY + 10, CATZ - 26); tgt = (CATX, BEDY + 7, CATZ - 8)
            img = bedroom(t, cam, tgt, 44, extra=[strap], grade=(1.05, 0.98, 0.9))
        return np.clip(img + flash * 0.7, 0, 1)
    if k == 10:  # 04：夜、机のPCの前の僕＋本物の画面
        c_, uu = cut(t, T, [0.45])
        dh = HEAD(64, FY, 52)
        ds = [me(64, 52, f=1, face="笑顔"), cat(54, FY + 16, 62, f=-1, t=t)]
        if c_ == 0:
            cam = lerp((30, 46, 20), (36, 40, 24), ease(uu)); tgt = (62, FY + 18, 62)
        else:
            cam = (40 + 3 * uu, FY + 34, 46); tgt = (64, FY + 26, 56)
        img = shoot("room1", cam, tgt, 50, ds, t=t, grade=(0.8, 0.8, 1.0), vign=0.5)
        st = min(3.2, 1.2 + u * 2.0)
        return panel(img, "04_open.mp4", st, 420)
    if k == 11:  # あなたは？：最初の部屋へ戻る（電球が光る）＋URL
        cam = lerp((44, 34, 18), (50, 40, 10), ease(u)); tgt = (16, FY + 14, 56)
        img = bedroom(t, cam, tgt, 52, bulb_s=0.7 + 0.3 * math.sin(t * 6) ** 2, face="笑顔")
        return url_corner(img, min(1.0, u * 3))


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
        os.makedirs('clips_voiceup', exist_ok=True)
        for k in [int(x) for x in sys.argv[1].split(',')]:
            render_clip(k, f'clips_voiceup/{k + 1:02d}.mp4')
