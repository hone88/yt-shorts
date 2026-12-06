"""33本目（長編）「もしも、「いただきます」を言わないと、町の明かりが消えるとしたら？」（台本 20261211）。感動系・約2分半・16場面。
台本: handoff/NEXT_DRAFT_itadakimasu.md（12/7 ゆうきOK）
登場人物はオリジナル：僕（グレーのパーカー）、隣のおじさん（白髪・茶色のカーディガン・紺のエプロン）、おじさんの奥さん（回想）。
町の窓の明かりは1つずつ数えられる（lit=何個ついているか）。掲示板の数字と、画面の明かりの数を合わせる。
使い方: python3 itadaki_voxel.py stills k:t,... out.png / python3 itadaki_voxel.py 0,2,4"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voxel import particles, ease, C, f32, Scene
from elevator_voxel import put
import story_voxel as SV
from story_voxel import H_, HEAD, aim, shoot, FY, P_BOKU, SEPIA, GOLD, CYAN, PINK, bento, sky_day
from kaguya2_voxel import cut, lerp

W, H, FPS = SV.W, SV.H, SV.FPS
N, O = 13, 11          # 声：僕（青山龍星）・おじさん（玄野武宏）
SCRIPT = [
    [(N, "このまちでは、「いただきます」をいわずにたべると、まちのあかりが、ひとつ、きえる。")],
    [(N, "ひとりぐらしをはじめて、はんとし。ごはんは、いつもスマホをみながら。ぼくは、いっかいも、いってない。")],
    [(O, "いただきます！いただきます！"), (N, "となりのおじさんは、まいしょく、かべがふるえるくらいのおおごえで、にかいいう。")],
    [(N, "ろうかですれちがうと、いつもおべんとうをふたつ。にかいいえば、あかりがふたつふえるとでも、おもってるのかな。")],
    [(N, "けいじばんの、のこりのあかりは、じゅうに。まちは、すこしずつ、くらくなっていった。")],
    [(N, "しょうてんがいも、シャッターばかり。みんな、いそがしかった。ぼくも。")],
    [(N, "あるよる、かべのむこうが、しずかだった。まどのそとで、あかいひかりが、まわっていた。")],
    [(N, "そのよるから、まちのあかりは、いっきにへった。のこりは、ひとつ。")],
    [(N, "つぎのひ、びょういんにいった。"), (O, "あれな、ひとつは、かあちゃんのぶんなんよ。")],
    [(N, "おくさんがなくなって、にじゅうねん。おじさんは、まいにち、ずっと、ふたりぶん、いってた。")],
    [(O, "ひとりぶんじゃ、さみしいけぇな。このまちのあかり、わしがまもっとったんかもな。"), (N, "まちのあかりは、ほとんど、おじさんのこえだった。")],
    [(N, "そのよる、まっくらなへやで、おべんとうをあけた。いうだけなのに、こえが、でなかった。")],
    [(N, "……いただきます。"), (N, "まどのそとに、あかりが、ひとつ、ついた。")],
    [(N, "たいいんのひ。しょうてんがいのみんなをよんで、ながいテーブルをならべた。"), (O, "せーの！")],
    [(O, "いただきます！"), (N, "まちは、いままでで、いちばん、あかるくなった。")],
    [(O, "いただきます！いただきます！"), (N, "いただきます！"), (N, "きょう、あなたは、いった？")],
]
_est = [sum(len(s) * 0.135 + 0.3 for _, s in sc) for sc in SCRIPT]
CLIPS = [round(max(3.0, x * 1.05), 1) for x in _est]
SV.CLIPS = CLIPS

P_ME = dict(P_BOKU)
P_OJI = {"髪": (0.78, 0.78, 0.76), "服": (0.55, 0.4, 0.28), "服2": (0.2, 0.32, 0.6), "下": (0.3, 0.3, 0.33), "靴": (0.2, 0.2, 0.22)}
P_OJI_PJ = {"髪": (0.78, 0.78, 0.76), "服": (0.62, 0.75, 0.9), "服2": (0.62, 0.75, 0.9), "下": (0.62, 0.75, 0.9), "靴": (0.9, 0.9, 0.9)}
P_YOUNG = {"髪": (0.1, 0.08, 0.07), "服": (0.55, 0.4, 0.28), "服2": (0.2, 0.32, 0.6), "下": (0.3, 0.3, 0.33), "靴": (0.2, 0.2, 0.22)}
P_WIFE = {"髪": (0.25, 0.15, 0.1), "服": (0.92, 0.72, 0.72), "服2": (0.97, 0.95, 0.9), "下": (0.45, 0.35, 0.3), "靴": (0.4, 0.3, 0.25)}
NIGHT = (0.85, 0.88, 1.1)
WARM = (1.1, 0.95, 0.8)
LIT_C = (1.7, 1.3, 0.72)
DARK_GLASS = (0.1, 0.12, 0.18)


def me(cx, cz, f=-1, face="ふつう", **kw):
    return H_(cx=cx, fy=kw.pop("fy", FY), cz=cz, P=P_ME, face=face, f=f, **kw)


def oji(cx, cz, f=-1, face="笑顔", P=None, fy=FY, **kw):
    return H_(cx=cx, fy=fy, cz=cz, P=P or P_OJI, face=face, f=f, apron=(P is None), **kw)


def holding(cx, cz, f, what="bento2", y0=None):
    """両手（arms='front'）の前に持たせる：お弁当2つ・スマホ"""
    def d(c, m):
        y = (FY + 17) if y0 is None else y0
        z = cz + f * 12
        if what == "bento2":
            bento(c, m, cx - 4, y, z - 3); bento(c, m, cx - 4, y + 4, z - 3)
        elif what == "bento":
            bento(c, m, cx - 4, y, z - 3)
        elif what == "phone":
            put(c, m, cx - 1, cx + 2, y + 2, y + 6, z - 1, z, (0.45, 0.7, 1.2), 4, 0.0)
    return d


# ---------------------------------------------------------------- 町（窓の明かりを1つずつ消せる）
def build_town():
    S = Scene(140, 80, 160)
    c, m = S.col, S.mat
    put(c, m, 0, 140, 0, FY, 0, 160, (0.32, 0.32, 0.35), 1, 0.04)
    for z in range(4, 150, 14):
        put(c, m, 69, 71, FY - 1, FY, z, z + 6, (0.85, 0.85, 0.8), 1, 0.0)
    put(c, m, 30, 50, 0, FY + 1, 0, 150, (0.6, 0.58, 0.55), 1, 0.04)
    put(c, m, 90, 110, 0, FY + 1, 0, 150, (0.6, 0.58, 0.55), 1, 0.04)
    rg = np.random.default_rng(11)
    wins = []
    cols = [(0.82, 0.78, 0.7), (0.65, 0.68, 0.74), (0.75, 0.58, 0.48), (0.86, 0.84, 0.8), (0.56, 0.6, 0.66)]
    for side, x0, x1 in (("L", 0, 30), ("R", 110, 140)):
        z = 0
        while z < 146:
            d = int(rg.integers(16, 24)); h = int(rg.integers(30, 66))
            put(c, m, x0, x1, FY, FY + h, z, min(150, z + d - 1), cols[int(rg.integers(0, 5))], 1, 0.03)
            fx = x1 - 1 if side == "L" else x0
            for y in range(FY + 6, FY + h - 4, 7):
                for zz in range(z + 2, min(148, z + d - 4), 5):
                    wins.append((fx, fx + 1, y, y + 4, zz, zz + 3))
            z += d
    put(c, m, 26, 114, FY, FY + 64, 150, 160, (0.78, 0.74, 0.68), 1, 0.03)       # 奥のアパート（正面）
    for y in range(FY + 6, FY + 60, 8):
        for x in range(30, 110, 6):
            if (x, y) == (66, FY + 22):
                continue
            wins.append((x, x + 4, y, y + 5, 149, 150))
    mywin = (66, 70, FY + 22, FY + 27, 149, 150)
    lamps = []
    for z in range(12, 150, 28):
        for x in (32, 107):
            put(c, m, x, x + 1, FY, FY + 30, z, z + 1, (0.28, 0.28, 0.3), 1, 0.0)
            lamps.append((x - 1, x + 2, FY + 30, FY + 31, z - 1, z + 2))
    # 掲示板（左の歩道・こちら向き）
    put(c, m, 34, 35, FY, FY + 14, 66, 67, (0.3, 0.25, 0.2), 1, 0.0); put(c, m, 47, 48, FY, FY + 14, 66, 67, (0.3, 0.25, 0.2), 1, 0.0)
    put(c, m, 33, 49, FY + 14, FY + 32, 66, 67, (0.42, 0.3, 0.2), 1, 0.03)
    put(c, m, 34, 48, FY + 15, FY + 31, 65, 66, (0.18, 0.32, 0.24), 1, 0.02)
    for b in wins + lamps:
        put(c, m, *b, DARK_GLASS, 3, 0.0)
    put(c, m, *mywin, DARK_GLASS, 3, 0.0)
    S.base_c, S.base_m = c.copy(), m.copy()
    S.wins = lamps + wins
    order = list(np.random.default_rng(5).permutation(len(S.wins)))
    hero = min(range(len(wins)), key=lambda i: abs(wins[i][0] - 48) + abs(wins[i][2] - (FY + 30)) + (0 if wins[i][4] == 149 else 999)) + len(lamps)
    order.remove(hero); order.insert(59, hero)       # 60→59 で消えるのは、最初のカットの真うしろの窓
    S.order = order; S.mywin = mywin
    S.sun = np.array([0.3, 0.6, -0.5]); S.sun /= np.linalg.norm(S.sun); S.sunc = C(0.22, 0.25, 0.42); S.amb = C(0.3, 0.32, 0.46)
    S.hor = C(0.12, 0.14, 0.3); S.top = C(0.02, 0.03, 0.1); S.sundisk = 0.0; S.fog0, S.fogk = 220, 500
    S.lights = []
    return S


def lights(n, mywin=False, extra=0.0):
    """町の明かりを n 個つける（描く関数）。n は小数可：最後の1つは途中の明るさ"""
    S = SV.get("town")
    n = max(0.0, min(float(n), len(S.wins)))
    k = int(n); fr = n - k
    L = [((70, FY + 36, z), (0.55, 0.45, 0.3), 46 * min(1, n / 120) + 1e-3) for z in (30, 80, 130)] if n >= 8 else []
    S.lights = L
    if "feast" in SV._S:
        SV._S["feast"].lights = L

    def d(c, m):
        for j, i in enumerate(S.order[:k + (1 if fr > 0.01 else 0)]):
            a = 1.0 if j < k else fr
            put(c, m, *S.wins[i], tuple(np.array(DARK_GLASS) * (1 - a) + np.array(LIT_C) * a), 4 if a > 0.3 else 3, 0.0)
        if mywin:
            put(c, m, *S.mywin, (1.9, 1.45, 0.75), 4, 0.0)
    return d


def build_corridor():
    """アパートの外廊下（夕方）：右に部屋のドア、左は手すりと夕空。人は z に歩く"""
    S = Scene(90, 60, 140)
    c, m = S.col, S.mat
    put(c, m, 20, 90, 0, FY, 0, 140, (0.62, 0.62, 0.6), 1, 0.04)
    put(c, m, 78, 80, FY, 52, 0, 140, (0.9, 0.86, 0.78), 1, 0.02)
    for z0 in (30, 84):
        put(c, m, 77, 78, FY, FY + 36, z0, z0 + 14, (0.45, 0.32, 0.22), 1, 0.03)
        put(c, m, 76.5, 77, FY + 16, FY + 18, z0 + 2, z0 + 4, (0.85, 0.75, 0.3), 1, 0.0)
        put(c, m, 77, 78, FY + 30, FY + 34, z0 + 16, z0 + 20, (0.95, 0.95, 0.93), 1, 0.0)
    put(c, m, 20, 22, FY, FY + 14, 0, 140, (0.5, 0.5, 0.52), 1, 0.02)
    put(c, m, 20, 80, 52, 54, 0, 140, (0.85, 0.85, 0.83), 1, 0.0)
    for z in range(10, 140, 30):
        put(c, m, 48, 52, 51, 52, z, z + 4, (1.6, 1.45, 1.1), 4, 0.0)
    S.base_c, S.base_m = c.copy(), m.copy()
    S.sun = np.array([-0.8, 0.35, 0.3]); S.sun /= np.linalg.norm(S.sun)
    S.sunc = C(1.5, 0.9, 0.5); S.amb = C(0.62, 0.55, 0.58); S.lights = [((50, 46, 60), (0.6, 0.5, 0.4), 60)]
    S.hor = C(1.4, 0.75, 0.42); S.top = C(0.4, 0.35, 0.62); S.fog0, S.fogk = 300, 500
    return S


def build_room():
    """僕の部屋：ちゃぶ台。うしろ（z=74）が、おじさんの部屋との壁"""
    S = SV.SETS["room1"]()
    c, m = S.col, S.mat
    put(c, m, 30, 56, FY + 8, FY + 9, 26, 40, (0.62, 0.44, 0.26), 1, 0.03)
    for x, z in ((31, 27), (54, 27), (31, 38), (54, 38)):
        put(c, m, x, x + 1, FY, FY + 8, z, z + 1, (0.5, 0.35, 0.2), 1, 0.0)
    S.base_c, S.base_m = c.copy(), m.copy()
    return S


def build_hospital():
    S = Scene(90, 60, 90)
    c, m = S.col, S.mat
    put(c, m, 0, 90, 0, FY, 0, 90, (0.82, 0.84, 0.84), 1, 0.02)
    put(c, m, 0, 90, FY, 58, 82, 84, (0.92, 0.95, 0.93), 1, 0.02)
    put(c, m, 2, 4, FY, 58, 0, 84, (0.9, 0.93, 0.91), 1, 0.02)
    m[60:84, FY + 20:FY + 44, 82:84] = 0                                          # 窓（昼の空）
    put(c, m, 56, 60, FY + 16, FY + 48, 81, 82, (0.75, 0.85, 0.8), 1, 0.03)       # カーテン
    put(c, m, 28, 56, FY, FY + 8, 50, 80, (0.85, 0.86, 0.88), 1, 0.02)           # ベッド
    put(c, m, 28, 56, FY + 8, FY + 10, 50, 80, (0.65, 0.78, 0.92), 1, 0.03)
    put(c, m, 32, 52, FY + 10, FY + 12, 72, 79, (0.97, 0.97, 0.97), 1, 0.0)
    put(c, m, 60, 70, FY, FY + 14, 66, 76, (0.75, 0.72, 0.68), 1, 0.03)          # 小さな棚
    put(c, m, 63, 67, FY + 14, FY + 20, 69, 73, (0.95, 0.6, 0.7), 1, 0.08)        # 花
    S.base_c, S.base_m = c.copy(), m.copy()
    sky_day(S)
    S.sun = np.array([0.2, 0.6, 0.75]); S.sun /= np.linalg.norm(S.sun); S.amb = C(0.75, 0.78, 0.8)
    return S


def build_feast():
    """退院の日の夜：町の通りに長いテーブル"""
    S = SV.get("town")
    T = Scene(140, 80, 160)
    T.__dict__.update({k: v for k, v in S.__dict__.items() if k not in ("col", "mat", "base_c", "base_m")})
    c, m = S.base_c.copy(), S.base_m.copy()
    put(c, m, 34, 106, FY + 10, FY + 12, 70, 84, (0.97, 0.97, 0.95), 1, 0.01)
    for x in (35, 104):
        for z in (71, 82):
            put(c, m, x, x + 1, FY, FY + 10, z, z + 1, (0.5, 0.35, 0.2), 1, 0.0)
    rg = np.random.default_rng(2)
    for x in range(38, 104, 8):
        for z in (72, 79):
            put(c, m, x, x + 4, FY + 12, FY + 14, z, z + 3, (0.97, 0.97, 0.97), 1, 0.0)
            put(c, m, x + 1, x + 3, FY + 14, FY + 15, z + 1, z + 2, [(0.98, 0.98, 0.95), (0.85, 0.45, 0.25), (0.35, 0.65, 0.3)][int(rg.integers(0, 3))], 1, 0.02)
    for x in range(36, 106, 4):                                                    # ちょうちん
        y = FY + 44 - int(5 * math.sin((x - 36) / 70 * math.pi))
        put(c, m, x, x + 2, y - 3, y, 76, 78, (1.6, 0.55, 0.35), 4, 0.0)
    T.col, T.mat, T.base_c, T.base_m = c, m, c.copy(), m.copy()
    return T


SV.SETS.update({"town": build_town, "corridor": build_corridor, "room": build_room, "hospital": build_hospital, "feast": build_feast})

DINERS = [((0.85, 0.35, 0.3), (0.2, 0.2, 0.25)), ((0.3, 0.5, 0.85), (0.3, 0.3, 0.3)), ((0.95, 0.85, 0.4), (0.25, 0.3, 0.45)),
          ((0.9, 0.9, 0.9), (0.4, 0.3, 0.2)), ((0.55, 0.35, 0.6), (0.2, 0.25, 0.4)), ((0.35, 0.7, 0.45), (0.3, 0.3, 0.32))]


def diners(t, happy=True):
    ds = []
    rg = np.random.default_rng(8)
    for i, x in enumerate(range(40, 104, 9)):
        if x in (67, 76):
            continue
        sh, lo = DINERS[i % 6]
        P = {"髪": [(0.1, 0.08, 0.07), (0.4, 0.26, 0.15), (0.7, 0.7, 0.68)][int(rg.integers(0, 3))], "服": sh, "服2": (0.95, 0.95, 0.95), "下": lo, "靴": (0.25, 0.25, 0.28)}
        ds.append(H_(cx=x, fy=FY, cz=90, P=P, f=-1, face="笑顔" if happy else "ふつう", sit=True, arms="up" if happy and (i % 2 == 0) else "down", bun=(i % 3 == 1)))
    return ds


def board(n_text, t, a=1.0, big=1.0):
    return [("のこりの明かり", 960, a, 50, (230, 240, 230)), (n_text, 1110, a, 150 * big, GOLD)]


def flash_red(img, t):
    p = 0.5 + 0.5 * math.sin(t * 9)
    return np.clip(img * np.array([1 + 0.55 * p, 1 - 0.25 * p, 1 - 0.25 * p], f32), 0, 1)


def glow(t, p, col=(1.8, 1.3, 0.6), n=36, r=10):
    def fx(img, depth, cam, tgt, fov):
        rg = np.random.default_rng(6)
        a = rg.uniform(0, 2 * math.pi, n); rr = r * min(1, t * 1.5) * rg.uniform(0.3, 1, n)
        q = np.stack([p[0] + np.cos(a) * rr, p[1] + rg.uniform(-4, 8, n) + t * 6, p[2] + np.sin(a) * rr], 1)
        particles(img, depth, cam, tgt, fov, q, np.tile(C(*col), (n, 1)) * (1.3 - 0.8 * min(1, t)), 1.0)
    return fx


def overlay(img, labels):
    """labels: [(文字, 画面のy, 濃さ, 文字の大きさpx, 色)]。見出し（y≈770）と字幕（y≈1300〜）の間に置く"""
    from PIL import ImageDraw
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for text, y, a, sz, col in labels:
        if a <= 0.01:
            continue
        f = SV.font(int(sz)); bb = d.textbbox((0, 0), text, font=f, anchor="mm")
        tw, th = bb[2] - bb[0], bb[3] - bb[1]; pad = sz * 0.3
        d.rounded_rectangle([W / 2 - tw / 2 - pad, y - th / 2 - pad * 0.8, W / 2 + tw / 2 + pad, y + th / 2 + pad * 0.8], radius=int(sz * 0.4),
                            fill=(15, 23, 42, int(190 * a)), outline=col + (int(255 * a),), width=max(3, int(sz) // 14))
        d.text((W / 2, y), text, font=f, fill=col + (int(255 * a),), anchor="mm")
    return np.asarray(Image.alpha_composite(im, lay).convert("RGB")).astype(f32) / 255


def _shoot(*a, lab=(), **kw):
    img = SV.shoot(*a, **kw)
    return overlay(img, lab) if lab else img


shoot = _shoot


def frame(k, t):
    T = CLIPS[k]; u = t / T
    if k == 0:   # 夜の町：無言で食べる→うしろの窓が「パチン」と消える → 町を引きで
        h = HEAD(44, FY, 40)
        c_, uu = cut(t, T, [0.5])
        if c_ == 0:
            n = 60 if t < 0.25 else 59
            cam, tgt, fov = aim(h, -1, 36 - 4 * uu, 0.3, 6, 50)
            return shoot("town", cam, tgt, fov, [lights(n), me(44, 40, f=-1, arms="front"), holding(44, 40, -1, "bento")], t=t, grade=NIGHT)
        n = 59 - 3 * ease(uu)
        cam = lerp((70, 30, -10), (70, 62, 6), ease(uu)); tgt = (70, FY + 18, 110)
        return shoot("town", cam, tgt, 56, [lights(n), me(44, 40, f=-1, arms="front")], t=t, grade=NIGHT)
    if k == 1:   # 夜の部屋：スマホとお弁当、無言
        h = HEAD(43, FY, 46, sit=True)
        c_, uu = cut(t, T, [0.45])
        ds = [me(43, 46, f=-1, sit=True, arms="front"), holding(43, 46, -1, "phone", FY + 12), lambda c, m: bento(c, m, 39, FY + 9, 30)]
        if c_ == 0:
            cam = lerp((40, FY + 40, 4), (42, FY + 34, 10), ease(uu)); tgt = (43, FY + 14, 40)
            return shoot("room", cam, tgt, 52, ds, t=t, grade=NIGHT)
        cam, tgt, fov = aim(h, -1, 26 - 3 * uu, 0.35, 3, 46)
        return shoot("room", cam, tgt, fov, ds, t=t, grade=NIGHT)
    if k == 2:   # 壁の向こうから「いただきます！×2」→ びくっ
        h = HEAD(43, FY, 46, sit=True)
        c_, uu = cut(t, T, [0.5])
        face = "驚き"
        ds = [me(43, 46, f=-1, sit=True, arms="front", face=face), holding(43, 46, -1, "phone", FY + 12)]
        tg = [("いただきます！！", 1010, min(1, t * 4), 82, GOLD)]
        if t > CLIPS[k] * 0.22:
            tg.append(("いただきます！！", 1150, min(1, (t - CLIPS[k] * 0.22) * 4), 82, GOLD))
        if c_ == 0:
            cam = (44, FY + 36, 4); tgt = (42, FY + 26, 74)
            return shoot("room", cam, tgt, 54, ds, t=t, grade=NIGHT, lab=tg, sh=0.6 if t < 0.4 or abs(t - CLIPS[k] * 0.22) < 0.3 else 0.0)
        cam, tgt, fov = aim(h, -1, 26, -0.3, 3, 46)
        return shoot("room", cam, tgt, fov, ds, t=t, grade=NIGHT)
    if k == 3:   # 外廊下ですれ違う：おじさんはお弁当を2つ
        c_, uu = cut(t, T, [0.45])
        oz = 110 - 14 * t; mz = 20 + 12 * t
        ds = [oji(58, oz, f=-1, arms="front", step=t * 1.4), holding(58, oz, -1, "bento2"), me(42, mz, f=1, step=t * 1.4)]
        if c_ == 0:
            cam = (50, FY + 40, oz - 50); tgt = (52, FY + 18, oz)
            return shoot("corridor", cam, tgt, 50, ds, t=t)
        oh = HEAD(58, FY, oz)
        cam, tgt, fov = aim(oh, -1, 30, 0.35, 2, 48)
        return shoot("corridor", cam, tgt, fov, ds, t=t, lab=[("2つ？", 1080, min(1, uu * 3), 90, CYAN)])
    if k == 4:   # 掲示板「のこり 12」→ 無言で食べる人たち
        c_, uu = cut(t, T, [0.45])
        if c_ == 0:
            cam = lerp((41, FY + 24, 30), (41, FY + 23, 38), ease(uu)); tgt = (41, FY + 22, 66)
            return shoot("town", cam, tgt, 46, [lights(12)], t=t, grade=NIGHT, lab=board("12", t))
        ds = []
        for i, (x, z) in enumerate(((40, 30), (100, 44), (96, 70), (44, 86), (100, 100))):
            P = {"髪": (0.12, 0.1, 0.08), "服": DINERS[i][0], "服2": (0.9, 0.9, 0.9), "下": DINERS[i][1], "靴": (0.25, 0.25, 0.28)}
            ds += [H_(cx=x, fy=FY, cz=z, P=P, f=-1, arms="front"), holding(x, z, -1, "phone")]
        cam = lerp((70, 50, -6), (70, 44, 4), ease(uu)); tgt = (70, FY + 16, 80)
        return shoot("town", cam, tgt, 54, [lights(12)] + ds, t=t, grade=NIGHT)
    if k == 5:   # 「のこり 5」→ シャッターの暗い通りを一人で歩く
        c_, uu = cut(t, T, [0.4])
        if c_ == 0:
            cam = lerp((41, FY + 23, 36), (41, FY + 22, 42), ease(uu)); tgt = (41, FY + 22, 66)
            return shoot("town", cam, tgt, 46, [lights(5)], t=t, grade=NIGHT, lab=board("5", t))
        z = 110 - 8 * t
        cam = (82, FY + 30, z - 50); tgt = (100, FY + 18, z)
        return shoot("town", cam, tgt, 50, [lights(5), me(100, z, f=-1, step=t * 1.3)], t=t, grade=NIGHT, vign=0.35)
    if k == 6:   # 静かな壁・窓に救急車の赤い光
        c_, uu = cut(t, T, [0.5])
        if c_ == 0:
            cam = lerp((46, FY + 36, 6), (46, FY + 34, 14), ease(uu)); tgt = (44, FY + 24, 74)
            img = shoot("room", cam, tgt, 50, [me(43, 50, f=1, face="ふつう")], t=t, grade=(0.85, 0.88, 1.1))
            return img
        h = HEAD(43, FY, 50)
        cam, tgt, fov = aim(h, -1, 20, -0.6, 2, 46)
        img = shoot("room", cam, tgt, fov, [me(43, 50, f=-1, face="驚き")], t=t, grade=(0.7, 0.72, 0.95))
        return flash_red(img, t)
    if k == 7:   # 「のこり 1」→ ほぼ真っ暗な町
        c_, uu = cut(t, T, [0.45])
        if c_ == 0:
            cam = lerp((41, FY + 23, 34), (41, FY + 22, 44), ease(uu)); tgt = (41, FY + 22, 66)
            return shoot("town", cam, tgt, 46, [lights(1)], t=t, grade=NIGHT, lab=board("1", t), sh=0.25 if uu < 0.1 else 0)
        cam = lerp((70, 70, 4), (70, 78, -8), ease(uu)); tgt = (70, FY + 10, 100)
        return shoot("town", cam, tgt, 58, [lights(4 - 3 * ease(min(1, uu * 2)))], t=t, grade=NIGHT)
    if k == 8:   # 病院：「あれな、ひとつは、母ちゃんの分なんよ」
        oh = HEAD(42, FY + 8, 62, sit=True)
        ds = [oji(42, 62, f=-1, P=P_OJI_PJ, fy=FY + 8, sit=True), me(68, 46, f=-1, face="驚き")]
        c_, uu = cut(t, T, [0.35])
        if c_ == 0:
            cam = lerp((30, FY + 34, 14), (34, FY + 32, 20), ease(uu)); tgt = (52, FY + 20, 58)
            return shoot("hospital", cam, tgt, 52, ds, t=t)
        cam, tgt, fov = aim(oh, -1, 26 - 3 * uu, 0.3, 3, 46)
        return shoot("hospital", cam, tgt, fov, ds, t=t)
    if k == 9:   # 回想：若いおじさんと奥さん、2人で「いただきます」→ 明かりが2つ
        c_, uu = cut(t, T, [0.5])
        ds = [H_(cx=45, fy=FY, cz=22, P=P_YOUNG, f=1, face="笑顔", sit=True, arms="front", apron=False),
              H_(cx=45, fy=FY, cz=56, P=P_WIFE, f=-1, face="笑顔", sit=True, arms="front", bun=True)]
        for x, z in ((41, 33), (41, 41)):
            ds.append(lambda c, m, x=x, z=z: (put(c, m, x, x + 7, FY + 15, FY + 18, z, z + 5, (0.97, 0.97, 0.95), 1, 0.0),
                                              put(c, m, x + 1, x + 6, FY + 18, FY + 19, z + 1, z + 4, (0.98, 0.98, 0.98), 1, 0.02)))
        tg = [("いただきます", 1060, min(1, uu * 3), 70, GOLD)]
        if c_ == 0:
            cam = (64, FY + 48, 2); tgt = (45, FY + 22, 56)
            return shoot("kitchen", cam, tgt, 52, ds, t=t, grade=SEPIA, vign=0.4, lab=tg)
        cam = (40, FY + 38, 78); tgt = (45, FY + 20, 24)
        fov = 50
        return shoot("kitchen", cam, tgt, fov, ds, t=t, grade=SEPIA, vign=0.4, fx=glow(uu, (45, FY + 30, 40)),
                     lab=[("いただきます", 1060, min(1, uu * 3), 70, GOLD)])
    if k == 10:  # 病院：「わしが守っとったんかもな」→ 二人
        oh = HEAD(42, FY + 8, 62, sit=True)
        ds = [oji(42, 62, f=-1, P=P_OJI_PJ, fy=FY + 8, sit=True), me(64, 48, f=-1, face="ふつう")]
        c_, uu = cut(t, T, [0.5])
        if c_ == 0:
            cam, tgt, fov = aim(oh, -1, 26, -0.25, 3, 46)
            return shoot("hospital", cam, tgt, fov, ds, t=t)
        cam = lerp((40, FY + 26, 6), (60, FY + 26, 10), ease(uu)); tgt = (54, FY + 22, 56)
        return shoot("hospital", cam, tgt, 52, ds, t=t, grade=WARM)
    if k == 11:  # 暗い部屋：口を開けて、閉じる
        h = HEAD(43, FY, 46, sit=True)
        face = "驚き" if (int(t * 1.6) % 2 == 1) else "ふつう"
        ds = [me(43, 46, f=-1, sit=True, face=face, arms="front"), lambda c, m: bento(c, m, 39, FY + 9, 30)]
        cam, tgt, fov = aim(h, -1, 24 - 2 * u, 0.15, 2, 44)
        return shoot("room", cam, tgt, fov, ds, t=t, grade=(0.55, 0.58, 0.85), vign=0.45)
    if k == 12:  # 「…いただきます」→ 町に明かりが1つ
        c_, uu = cut(t, T, [0.45])
        if c_ == 0:
            h = HEAD(43, FY, 46, sit=True)
            cam, tgt, fov = aim(h, -1, 24, 0.0, 2, 44)
            return shoot("room", cam, tgt, fov, [me(43, 46, f=-1, sit=True, face="決意", arms="front"), lambda c, m: bento(c, m, 39, FY + 9, 30)],
                         t=t, grade=(0.6, 0.62, 0.88), vign=0.45)
        on = uu > 0.15
        cam = lerp((68, 44, 70), (68, 40, 90), ease(uu)); tgt = (68, FY + 24, 150)
        return shoot("town", cam, tgt, 46, [lights(1, mywin=on)], t=t, grade=NIGHT, fx=glow(max(0, uu - 0.15), (68, FY + 25, 147)) if on else None)
    if k == 13:  # 退院の日：長いテーブル「せーの」
        c_, uu = cut(t, T, [0.5])
        ds = diners(t, happy=False) + [oji(67, 90, f=-1, face="笑顔", sit=True), me(76, 90, f=-1, face="笑顔", sit=True)]
        if c_ == 0:
            cam = lerp((70, 60, 20), (70, 50, 34), ease(uu)); tgt = (70, FY + 14, 84)
            return shoot("feast", cam, tgt, 56, [lights(2, True)] + ds, t=t, grade=NIGHT)
        oh = HEAD(71, FY, 90, sit=True)
        cam, tgt, fov = aim(oh, -1, 34, 0.0, 8, 50)
        return shoot("feast", cam, tgt, fov, [lights(2, True)] + ds, t=t, grade=NIGHT, lab=[("せーの", 1080, min(1, uu * 3), 90, CYAN)])
    if k == 14:  # 「いただきます！！」→ 町じゅうの明かりがつく
        c_, uu = cut(t, T, [0.35])
        ds = diners(t, happy=True) + [oji(67, 90, f=-1, face="笑顔", sit=True, arms="up"), me(76, 90, f=-1, face="笑顔", sit=True, arms="up")]
        if c_ == 0:
            n = 2 + 600 * ease(min(1, uu * 1.2))
            cam = (70, 40, 44); tgt = (70, FY + 20, 90)
            return shoot("feast", cam, tgt, 54, [lights(n, True)] + ds, t=t, grade=NIGHT,
                         lab=[("いただきます！！", 1080, min(1, uu * 5), 96, GOLD)], sh=0.4 if uu < 0.15 else 0)
        cam = lerp((70, 52, 20), (70, 76, -14), ease(uu)); tgt = (70, FY + 18, 100)
        return shoot("feast", cam, tgt, 60, [lights(999, True)] + ds, t=t, grade=(1.0, 0.98, 1.05),
                     lab=[("のこりの明かり 999+", 1080, min(1, uu * 3), 78, GOLD)], fx=glow(uu, (70, FY + 30, 80), (1.8, 1.2, 0.5), 80, 30))
    if k == 15:  # 壁ごしに2つの声 → 僕が手を合わせる → こっちを見る
        c_, uu = cut(t, T, [0.5])
        ds = [me(43, 46, f=-1, sit=True, face="笑顔", arms="front"), lambda c, m: bento(c, m, 39, FY + 9, 30)]
        if c_ == 0:
            tg = [("いただきます！", 1010, min(1, uu * 4), 80, GOLD), ("いただきます！", 1150, min(1, max(0, uu - 0.3) * 4), 80, GOLD)]
            cam = (44, FY + 36, 4); tgt = (42, FY + 26, 74)
            return shoot("room", cam, tgt, 54, ds, t=t, grade=WARM, lab=tg)
        h = HEAD(43, FY, 46, sit=True)
        cam, tgt, fov = aim(h, -1, 24 - 3 * uu, 0.0, 2, 44)
        return shoot("room", cam, tgt, fov, ds, t=t, grade=WARM)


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
    if sys.argv[1] == 'clips':
        print(CLIPS, sum(CLIPS))
    elif sys.argv[1] == 'stills':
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
        os.makedirs('clips_itadaki', exist_ok=True)
        for k in [int(x) for x in sys.argv[1].split(',')]:
            render_clip(k, f'clips_itadaki/{k + 1:02d}.mp4')
