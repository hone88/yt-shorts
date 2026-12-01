"""30本目「もしも、牡蠣が100倍の大きさだったら？」（台本 20261203）。勝手にPR系：焼がきのはやし（宮島・表参道商店街）。
11/30 の反省：切り替えの回数だけでなく「背景の色・場所」が変わるように。1コマ目から動く＋最初の約1秒でオチの絵（焼きがき）を見せる。
場所：焼き台（オレンジ）→海（青）→港とバス（灰）→夕方のクレーン（だいだい）→海の中（深い青）→お風呂（白・水色）→プール5つ（空から）→港（焼けない）→商店街（木と赤）→焼き台→海（ループ）
登場人物はオリジナル：僕（白シャツ・紺ズボン）。
使い方: python3 oyster_voxel.py stills k:t,... out.png / python3 oyster_voxel.py 0,2,4"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voxel import Scene, particles, ease, C, f32
import story_voxel as SV
from story_voxel import H_, HEAD, aim, shoot, crowd, FY, sky_day
from elevator_voxel import put
from kaguya2_voxel import cut, lerp

W, H, FPS = SV.W, SV.H, SV.FPS
LINES = ["もしも、かきが、ひゃくばいの、おおきさだったら？",
         "からのながさ、じゅっセンチが、じゅうメートル。バスいちだいぶん。",
         "おもさは、ひゃくまんばい。いっこひゃくグラムなら、やく、ひゃくトン。",
         "かきは、うみのみずをすいこんで、こして、きれいにしている。",
         "ふつうのいっこで、いちにちに、やく、にひゃくリットル。おふろいっぱいぶん。",
         "ひゃくばいなら、えらのひろさはいちまんばい。いちにちに、にじゅうごメートルプール、やく、ごはいぶん。",
         "でも、じゅうメートルのかきは、やけない。",
         "みやじまの、おもてさんどうしょうてんがい、やきがきのはやしは、やきがき、はっしょうのみせといわれています。",
         "さんねんそだてた、おおきめのかきを、からごと、やく。",
         "ちょうどいいおおきさが、いちばん。じゃあ、ひゃくばいだったら？"]
_est = [len(s) * 0.135 + 0.3 for s in LINES]
CLIPS = [round(x * 1.05, 1) for x in _est]
SV.CLIPS = CLIPS
P_STU = {"髪": (0.1, 0.08, 0.07), "服": (0.95, 0.95, 0.95), "服2": (0.85, 0.85, 0.88), "下": (0.14, 0.17, 0.3), "靴": (0.3, 0.2, 0.14)}
EVE = (1.1, 0.85, 0.68)
SHELL = [(0.55, 0.5, 0.45), (0.42, 0.38, 0.34), (0.66, 0.6, 0.52), (0.35, 0.33, 0.32), (0.6, 0.52, 0.42)]
MEAT, MANTLE = (1.0, 0.92, 0.76), (0.35, 0.3, 0.28)


def me(cx, cz, f=1, face="ふつう", fy=FY, **kw):
    return H_(cx=cx, fy=fy, cz=cz, P=P_STU, face=face, f=f, **kw)


# ---------------------------------------------------------------- 牡蠣
def oyster(cx, cy, cz, L, open_=0.0, ang=0.0, grilled=False, wet=False):
    """長さ L ボクセルの牡蠣。open_ 0→1 で上の殻が開く（中身が見える）。ang は水平の向き。"""
    def d(c, m):
        nx, ny, nz = m.shape
        r = int(L * 0.6) + 2
        x0, x1 = max(0, int(cx - r)), min(nx, int(cx + r)); z0, z1 = max(0, int(cz - r)), min(nz, int(cz + r))
        y0, y1 = max(0, int(cy - L * 0.05)), min(ny, int(cy + L * 0.32) + 1)
        if x0 >= x1 or z0 >= z1 or y0 >= y1:
            return
        X, Y, Z = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5, np.arange(z0, z1) + 0.5, indexing="ij")
        ca, sa = math.cos(ang), math.sin(ang)
        u = ((X - cx) * ca + (Z - cz) * sa) / (L / 2)          # 長い方
        v = (-(X - cx) * sa + (Z - cz) * ca) / (L * 0.3)        # 幅
        h = (Y - cy) / (L * 0.12)
        rr = u ** 2 + v ** 2 * (1 + 0.45 * u)                  # しずく形
        ang_ = np.arctan2(v, u)
        wob = 0.10 * np.sin(ang_ * 11 + 1.3) + 0.06 * np.sin(ang_ * 23) + 0.05 * np.sin(u * 7 + v * 3)
        cup = (rr < 1 + wob) & (h > -0.6 + 0.6 * rr) & (h < 0.15)          # 下の殻（おわん）
        top_h = 0.15 + (1.1 - 0.9 * rr) * (1 - open_)
        lid = (rr < 0.97 + wob) & (h >= 0.15) & (h < np.maximum(0.35, top_h + 0.25 * (1 - open_)))
        if open_ > 0.05:
            lid = lid & (h < 0.4)
        meat = (rr < 0.62) & (h > -0.05) & (h < 0.32 + 0.12 * (1 - rr)) & (open_ > 0.05)
        nse = 0.5 + 0.5 * np.sin(X * 0.9 + Z * 0.7) * np.sin(Z * 1.3 - X * 0.4 + Y * 0.8)
        ring = (np.floor(np.sqrt(rr) * 4 + wob * 8 + nse * 2.2) % len(SHELL)).astype(int)
        cols = np.array(SHELL, f32)[ring] * (0.85 + 0.3 * nse[..., None])
        if wet:
            cols = cols * 0.8 + np.array([0.05, 0.08, 0.1], f32)
        sl = (slice(x0, x1), slice(y0, y1), slice(z0, z1))
        for mask, col in ((cup | (lid & ~meat), None), (meat, MEAT)):
            if not mask.any():
                continue
            cc = c[sl]; mm = m[sl]
            if col is None:
                cc[mask] = cols[mask] * (1 + 0.08 * np.sin(X[mask] * 3.1 + Z[mask] * 2.3))[..., None]
            else:
                edge = rr[mask] > 0.42
                base = np.where(edge[:, None], np.array(MANTLE, f32), np.array(col, f32))
                if grilled:
                    base = base * np.array([1.05, 0.95, 0.8], f32)
                cc[mask] = base
            mm[mask] = 1
            c[sl] = cc; m[sl] = mm
    return d


# ---------------------------------------------------------------- セット
def _water(c, m, nx, nz, y, col=(0.08, 0.32, 0.62)):
    put(c, m, 0, nx, 0, y - 1, 0, nz, (0.05, 0.18, 0.4), 1, 0.04)
    put(c, m, 0, nx, y - 1, y, 0, nz, col, 3, 0.08)


def build_grill():
    """焼き台のアップ：炭が赤く光り、網の上に牡蠣。奥は暗いお店。"""
    S = Scene(80, 50, 80)
    c, m = S.col, S.mat
    put(c, m, 0, 80, 0, 6, 0, 80, (0.25, 0.2, 0.17), 1, 0.05)
    put(c, m, 14, 66, 6, 16, 14, 66, (0.35, 0.33, 0.33), 1, 0.05)            # 台
    put(c, m, 16, 64, 15, 17, 16, 64, (1.8, 0.55, 0.15), 4, 0.25)          # 炭
    for x in range(16, 64, 3):
        put(c, m, x, x + 1, 19, 20, 16, 64, (0.18, 0.18, 0.2), 1, 0.0)        # 網
    put(c, m, 0, 80, 6, 50, 76, 80, (0.4, 0.26, 0.16), 1, 0.06)              # 奥の板壁
    put(c, m, 10, 30, 30, 40, 75, 76, (0.85, 0.15, 0.12), 1, 0.03)          # のれん（赤）
    put(c, m, 50, 70, 30, 40, 75, 76, (0.12, 0.18, 0.45), 1, 0.03)          # のれん（紺）
    S.base_c, S.base_m = c.copy(), m.copy()
    S.sun = np.array([0.2, 0.7, -0.6]); S.sun /= np.linalg.norm(S.sun)
    S.sunc = C(0.9, 0.75, 0.6); S.amb = C(0.45, 0.38, 0.35)
    S.lights = [((40, 22, 40), (1.6, 0.7, 0.3), 30)]
    S.hor = C(0.35, 0.22, 0.15); S.top = C(0.15, 0.1, 0.08); S.fog0, S.fogk = 120, 300; S.sundisk = 0.0
    return S


def build_sea():
    S = Scene(160, 70, 200)
    c, m = S.col, S.mat
    _water(c, m, 160, 200, 12)
    for i, (x, z) in enumerate([(20, 150), (60, 170), (110, 160), (140, 185)]):   # いかだ
        put(c, m, x, x + 26, 11, 13, z, z + 14, (0.55, 0.42, 0.28), 1, 0.06)
    put(c, m, 0, 160, 12, 30, 196, 200, (0.25, 0.42, 0.3), 1, 0.08)           # 向こうの島
    put(c, m, 30, 100, 30, 44, 197, 200, (0.22, 0.38, 0.27), 1, 0.08)
    S.base_c, S.base_m = c.copy(), m.copy()
    sky_day(S); S.fog0, S.fogk = 140, 260
    return S


def build_harbor():
    """港：コンクリートの岸壁・海・道とバス（10m の牡蠣が横たわる）"""
    S = Scene(240, 90, 180)
    c, m = S.col, S.mat
    _water(c, m, 240, 180, FY)
    put(c, m, 0, 240, 0, FY + 2, 0, 110, (0.62, 0.62, 0.6), 1, 0.05)         # 岸壁
    put(c, m, 0, 240, FY + 1, FY + 2, 60, 62, (0.95, 0.85, 0.2), 1, 0.0)       # 黄色い線
    for x in range(10, 240, 40):
        put(c, m, x, x + 4, FY + 2, FY + 6, 106, 110, (0.3, 0.3, 0.32), 1, 0.0)  # ボラード
    for x0 in (0, 120):                                                     # 倉庫
        put(c, m, x0 + 10, x0 + 100, FY + 2, FY + 48, 0, 16, [(0.75, 0.42, 0.3), (0.45, 0.6, 0.75)][x0 // 120], 1, 0.04)
    S.base_c, S.base_m = c.copy(), m.copy()
    sky_day(S); S.fog0, S.fogk = 200, 400
    return S


def bus(x0, z0):
    def d(c, m):
        put(c, m, x0, x0 + 200, FY + 4, FY + 56, z0, z0 + 44, (0.85, 0.2, 0.18), 1, 0.03)
        put(c, m, x0, x0 + 200, FY + 34, FY + 50, z0 - 1, z0, (0.25, 0.35, 0.45), 3, 0.02)
        put(c, m, x0, x0 + 200, FY + 56, FY + 58, z0, z0 + 44, (0.95, 0.95, 0.95), 1, 0.02)
        for xx in (x0 + 30, x0 + 160):
            put(c, m, xx, xx + 18, FY + 2, FY + 14, z0 - 2, z0 + 46, (0.1, 0.1, 0.1), 1, 0.02)
    return d


def crane(x, z, hook_y):
    def d(c, m):
        put(c, m, x, x + 8, FY, 88, z, z + 8, (0.95, 0.75, 0.1), 1, 0.03)
        put(c, m, x - 90, x + 20, 82, 88, z, z + 8, (0.95, 0.75, 0.1), 1, 0.03)
        put(c, m, x - 72, x - 71, int(hook_y), 82, z + 3, z + 5, (0.15, 0.15, 0.15), 1, 0.0)
    return d


def build_under():
    S = Scene(120, 80, 140)
    c, m = S.col, S.mat
    put(c, m, 0, 120, 0, 8, 0, 140, (0.75, 0.68, 0.5), 1, 0.1)
    rg = np.random.default_rng(4)
    for _ in range(30):
        x, z = int(rg.integers(0, 120)), int(rg.integers(0, 140)); h = int(rg.integers(6, 22))
        put(c, m, x, x + 2, 8, 8 + h, z, z + 2, (0.2, 0.55, 0.3), 1, 0.1)      # 海草
    S.base_c, S.base_m = c.copy(), m.copy()
    S.sun = np.array([0.1, 1.0, 0.1]); S.sun /= np.linalg.norm(S.sun)
    S.sunc = C(0.6, 0.85, 1.0); S.amb = C(0.25, 0.45, 0.6)
    S.hor = C(0.05, 0.3, 0.5); S.top = C(0.3, 0.7, 0.9); S.fog0, S.fogk = 20, 90; S.sundisk = 0.0
    return S


def build_bath():
    S = Scene(90, 60, 90)
    c, m = S.col, S.mat
    for x in range(0, 90, 6):
        for z in range(0, 90, 6):
            put(c, m, x, x + 6, 0, FY, z, z + 6, (0.9, 0.95, 1.0) if (x + z) // 6 % 2 else (0.75, 0.85, 0.95), 1, 0.02)
    put(c, m, 0, 90, FY, 60, 84, 90, (0.45, 0.75, 0.85), 1, 0.04)               # 壁（タイル）
    put(c, m, 20, 76, FY, FY + 20, 52, 84, (0.97, 0.97, 0.98), 1, 0.02)       # 湯ぶね
    put(c, m, 23, 73, FY + 4, FY + 20, 55, 81, (0.15, 0.6, 0.9), 3, 0.08)       # お湯
    S.base_c, S.base_m = c.copy(), m.copy()
    S.sun = np.array([0.3, 0.8, -0.4]); S.sun /= np.linalg.norm(S.sun)
    S.sunc = C(1.0, 1.0, 1.0); S.amb = C(0.7, 0.72, 0.78); S.lights = []
    S.hor = C(0.9, 0.95, 1.0); S.top = C(0.7, 0.8, 0.95); S.fog0, S.fogk = 200, 400
    return S


def build_pools():
    """空から：プール5つ（25m）と大きな牡蠣"""
    S = Scene(240, 50, 240)
    c, m = S.col, S.mat
    put(c, m, 0, 240, 0, FY, 0, 240, (0.4, 0.62, 0.32), 1, 0.08)
    for i in range(5):
        x0 = 14 + i * 44
        put(c, m, x0, x0 + 36, FY - 1, FY + 1, 60, 170, (0.85, 0.85, 0.82), 1, 0.03)
        put(c, m, x0 + 2, x0 + 34, FY, FY + 1, 62, 168, (0.2, 0.75, 0.95), 3, 0.05)
        for z in range(70, 168, 12):
            put(c, m, x0 + 2, x0 + 34, FY + 1, FY + 2, z, z + 1, (0.95, 0.95, 0.95), 1, 0.0)
    S.base_c, S.base_m = c.copy(), m.copy()
    sky_day(S); S.fog0, S.fogk = 250, 500
    return S


def build_sando():
    """商店街：木の店が両側にならび、のれん・ちょうちん。"""
    S = Scene(110, 70, 160)
    c, m = S.col, S.mat
    put(c, m, 0, 110, 0, FY, 0, 160, (0.66, 0.6, 0.52), 1, 0.05)               # 石だたみ
    for z in range(0, 160, 8):
        put(c, m, 0, 110, FY - 1, FY, z, z + 1, (0.55, 0.5, 0.44), 1, 0.0)
    rg = np.random.default_rng(7)
    for side, x0, x1 in (("L", 0, 26), ("R", 84, 110)):
        z = 0
        while z < 160:
            d = int(rg.integers(18, 26))
            put(c, m, x0, x1, FY, FY + 34, z, z + d - 1, (0.42, 0.27, 0.16), 1, 0.06)
            put(c, m, x0 - 2 if side == "R" else x0, x1 + (2 if side == "L" else 0), FY + 34, FY + 37, z - 1, z + d, (0.2, 0.2, 0.24), 1, 0.03)
            fx = x1 if side == "L" else x0 - 1
            nc = [(0.85, 0.15, 0.12), (0.12, 0.18, 0.45), (0.95, 0.92, 0.85)][int(rg.integers(0, 3))]
            put(c, m, fx, fx + 1, FY + 18, FY + 28, z + 3, z + d - 4, nc, 1, 0.02)    # のれん
            put(c, m, fx, fx + 1, FY + 2, FY + 18, z + 3, z + d - 4, (1.4, 1.1, 0.7), 4, 0.05)  # 明るい店先
            lx = x1 + 2 if side == "L" else x0 - 4
            put(c, m, lx, lx + 2, FY + 29, FY + 33, z + d // 2, z + d // 2 + 2, (1.8, 0.6, 0.3), 4, 0.03)  # ちょうちん
            z += d
    S.base_c, S.base_m = c.copy(), m.copy()
    sky_day(S); S.sunc = C(1.2, 1.0, 0.8); S.fog0, S.fogk = 120, 260
    return S


def deer(x, z, f=1, t=0.0):
    def d(c, m):
        B = (0.6, 0.4, 0.22)
        put(c, m, x - 4, x + 4, FY + 12, FY + 20, z - 9, z + 9, B, 1, 0.05)
        for dz in (-7, 6):
            for dx in (-3, 2):
                put(c, m, x + dx, x + dx + 2, FY, FY + 12, z + dz, z + dz + 2, B, 1, 0.05)
        hz = z + 9 * f
        put(c, m, x - 2, x + 2, FY + 20, FY + 28, hz - 2, hz + 2, B, 1, 0.05)
        put(c, m, x - 2, x + 2, FY + 24, FY + 28, hz + 2 * f - 2, hz + 2 * f + 3, B, 1, 0.05)
        put(c, m, x - 3, x - 2, FY + 28, FY + 33, hz - 1, hz, (0.9, 0.85, 0.7), 1, 0.0)
        put(c, m, x + 2, x + 3, FY + 28, FY + 33, hz - 1, hz, (0.9, 0.85, 0.7), 1, 0.0)
        for dx in (-2, 1):
            put(c, m, x + dx, x + dx + 1, FY + 26, FY + 27, hz + 2 * f + (2 if f > 0 else -3), hz + 2 * f + (3 if f > 0 else -2), (0.05, 0.05, 0.05), 1, 0.0)
    return d


SV.SETS.update({"grill": build_grill, "sea": build_sea, "harbor": build_harbor, "under": build_under,
                "bath": build_bath, "pools": build_pools, "sando": build_sando})


# ---------------------------------------------------------------- 粒（湯気・しぶき・水の流れ）
def steam(t, x, y, z, n=40, spread=14):
    def fx(img, depth, cam, tgt, fov):
        rg = np.random.default_rng(1)
        ph = (rg.random(n) + t * 0.6) % 1
        p = np.stack([x + rg.uniform(-spread, spread, n) + 3 * np.sin(ph * 6 + rg.random(n) * 6), y + ph * 22, z + rg.uniform(-spread, spread, n)], 1)
        particles(img, depth, cam, tgt, fov, p, np.tile(C(1.3, 1.3, 1.3), (n, 1)) * (1 - ph[:, None]) * 0.9, 0.9)
    return fx


def splash(t, x, y, z, n=120, r=40):
    def fx(img, depth, cam, tgt, fov):
        rg = np.random.default_rng(2)
        a = rg.uniform(0, 2 * math.pi, n); sp = rg.uniform(0.4, 1.0, n)
        tt = min(t, 1.4)
        p = np.stack([x + np.cos(a) * r * sp * tt, y + 50 * sp * tt - 40 * tt * tt, z + np.sin(a) * r * sp * tt], 1)
        particles(img, depth, cam, tgt, fov, p, np.tile(C(1.3, 1.4, 1.5), (n, 1)), 1.1)
    return fx


def flow(t, x, y, z, n=90):
    """海の水が、牡蠣に吸いこまれていく粒"""
    def fx(img, depth, cam, tgt, fov):
        rg = np.random.default_rng(3)
        ph = (rg.random(n) + t * 0.5) % 1
        a = rg.uniform(0, 2 * math.pi, n); r = 50 * (1 - ph)
        p = np.stack([x + np.cos(a) * r, y + 4 + rg.uniform(-6, 16, n) * (1 - ph), z + np.sin(a) * r], 1)
        particles(img, depth, cam, tgt, fov, p, np.tile(C(0.7, 1.1, 1.4), (n, 1)), 0.8)
    return fx


def both(*fs):
    def fx(*a):
        for f in fs:
            f(*a)
    return fx


# ---------------------------------------------------------------- 場面
def grill_shot(t, T, u, z_push=0.0):
    """焼き台：牡蠣3つ（開いて、ぐつぐつ）"""
    ds = [oyster(30, 20, 36, 16, open_=1.0, ang=0.4, grilled=True), oyster(50, 20, 40, 16, open_=1.0, ang=-0.3, grilled=True),
          oyster(40, 20, 54, 15, open_=0.6 + 0.4 * min(1, u * 2), ang=0.1, grilled=True)]
    cam = lerp((40, 46, 6), (40, 36, 18 + z_push), ease(u)); tgt = (40, 18, 46)
    return shoot("grill", cam, tgt, 50, ds, t=t, fx=steam(t, 40, 22, 44), vign=0.35)


def sea_rise(t, T, u):
    """海から、10m の牡蠣がザバーンと出てくる"""
    y = -10 + 24 * ease(min(1, u * 1.6))
    cam = lerp((80, 40, 20), (80, 30, 40), ease(u)); tgt = (80, 18, 120)
    return shoot("sea", cam, tgt, 52, [oyster(80, y, 120, 90, open_=0.0, ang=0.3, wet=True)], t=t, fx=splash(u * T, 80, 14, 120))


def frame(k, t):
    T = CLIPS[k]; u = t / T
    if k == 0:   # 焼きがき（オチを先に）→ 海から巨大な牡蠣
        c_, uu = cut(t, T, [0.3])
        if c_ == 0:
            return grill_shot(t, T, uu, 8)
        return sea_rise(uu * T * 0.7, T * 0.7, uu)
    if k == 1:   # 港：10m の牡蠣とバス、僕が見上げる
        c_, uu = cut(t, T, [0.5])
        ds = [oyster(110, FY + 2, 78, 200, ang=0.0), bus(10, 2)]
        if c_ == 0:
            cam = lerp((0, 70, 170), (60, 60, 175), ease(uu)); tgt = (110, FY + 10, 60)
            return shoot("harbor", cam, tgt, 56, ds, t=t)
        h = HEAD(60, FY, 112)
        cam = (236 - 4 * uu, FY + 24, 104 + 4 * uu); tgt = (110, FY + 22, 50)
        return shoot("harbor", cam, tgt, 58, ds, t=t)
    if k == 2:   # 夕方：クレーンでつり上げる（ゆれる）
        sw = 3 * math.sin(t * 2.2)
        y = FY + 4 + 22 * ease(min(1, u * 1.3))
        ds = [crane(190, 120, y + 22), oyster(118 + sw, y, 124, 150, ang=0.1)]
        cam = lerp((20, 44, 64), (34, 34, 54), ease(u)); tgt = (120, y + 14, 124)
        return shoot("harbor", cam, tgt, 60, ds, t=t, grade=EVE, sh=0.4 if u < 0.15 else 0.0)
    if k == 3:   # 海の中：水を吸いこむ
        c_, uu = cut(t, T, [0.5])
        o = oyster(60, 8, 70, 46, open_=0.18)
        if c_ == 0:
            cam = lerp((20, 30, 10), (35, 24, 20), ease(uu)); tgt = (60, 12, 70)
        else:
            cam = lerp((60, 20, 34), (60, 18, 42), ease(uu)); tgt = (60, 10, 70)
        return shoot("under", cam, tgt, 50, [o], t=t, fx=flow(t, 60, 8, 70))
    if k == 4:   # お風呂1杯：湯ぶねの横で僕＋小さな牡蠣
        c_, uu = cut(t, T, [0.5])
        ds = [me(34, 42, f=1, face="驚き"), oyster(50, FY + 20, 53, 9, ang=0.3)]
        if c_ == 0:
            cam = lerp((56, FY + 62, 18), (52, FY + 54, 24), ease(uu)); tgt = (48, FY + 14, 66)
            return shoot("bath", cam, tgt, 54, ds, t=t)
        cam = (48 + 6 * uu, FY + 28, 36); tgt = (48, FY + 18, 54)
        return shoot("bath", cam, tgt, 46, ds, t=t, fx=steam(t, 48, FY + 18, 66, 30, 20))
    if k == 5:   # 空から：プール5つ。カメラが上がっていく
        n_on = int(min(5, 1 + u * 6))
        def fill(c, m):
            for i in range(n_on, 5):
                x0 = 14 + i * 44
                put(c, m, x0 + 2, x0 + 34, FY, FY + 1, 62, 168, (0.55, 0.55, 0.55), 1, 0.03)
        ds = [fill, oyster(120, FY, 205, 60, open_=0.15)]
        cam = lerp((120, 70, 250), (120, 160, 235), ease(u)); tgt = (120, FY, 130)
        return shoot("pools", cam, tgt, 56, ds, t=t, fx=flow(t, 120, FY, 205, 60))
    if k == 6:   # 焼けない：港で小さな焼き台と巨大な牡蠣
        c_, uu = cut(t, T, [0.45])
        def gr(c, m):
            put(c, m, 66, 80, FY + 2, FY + 10, 94, 104, (0.3, 0.3, 0.3), 1, 0.03)
            put(c, m, 67, 79, FY + 9, FY + 10, 95, 103, (1.8, 0.55, 0.15), 4, 0.2)
        ds = [oyster(120, FY + 2, 50, 200), gr, me(56, 100, f=1, face="驚き", arms="front")]
        if c_ == 0:
            cam = lerp((30, FY + 28, 160), (36, FY + 24, 152), ease(uu)); tgt = (70, FY + 16, 92)
            return shoot("harbor", cam, tgt, 56, ds, t=t, grade=(1.05, 0.98, 0.95))
        h = HEAD(56, FY, 100)
        cam, tgt, fov = aim(h, 1, 22 - 3 * uu, 0.4, 2, 46)
        return shoot("harbor", cam, tgt, fov, ds, t=t)
    if k == 7:   # 商店街：歩いていく・鹿
        dr, _ = crowd(10, 5, 34, 76, 10, 150, t)
        ds = dr + [deer(48, 70, f=-1), me(64, 40 + 6 * t, f=1, step=t * 1.4)]
        c_, uu = cut(t, T, [0.55])
        if c_ == 0:
            cam = lerp((55, 50, 0), (55, 44, 16), ease(uu)); tgt = (55, FY + 18, 80)
            return shoot("sando", cam, tgt, 54, ds, t=t)
        cam = (30, FY + 30, 40 + 6 * t + 30); tgt = (64, FY + 22, 40 + 6 * t)
        return shoot("sando", cam, tgt, 50, ds, t=t)
    if k == 8:   # 殻ごと焼く → 僕の笑顔（商店街の店先）
        c_, uu = cut(t, T, [0.55])
        if c_ == 0:
            return grill_shot(t, T, uu, 14)
        h = HEAD(55, FY, 60)
        cam, tgt, fov = aim(h, -1, 24 - 3 * uu, 0.35, 2, 46)
        return shoot("sando", cam, tgt, fov, [me(55, 60, f=-1, face="笑顔")], t=t, fx=steam(t, 55, FY + 26, 52, 16, 6))
    if k == 9:   # ちょうどいい → じゃあ100倍なら？（最初の海へ戻る）
        c_, uu = cut(t, T, [0.5])
        if c_ == 0:
            return grill_shot(t, T, uu * 0.6, 4)
        return sea_rise(uu * T * 0.5 * 0.5, T * 0.5, uu * 0.5)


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
        os.makedirs('clips_oyster', exist_ok=True)
        for k in [int(x) for x in sys.argv[1].split(',')]:
            render_clip(k, f'clips_oyster/{k + 1:02d}.mp4')
