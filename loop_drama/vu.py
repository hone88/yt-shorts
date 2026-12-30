"""VOICEUP「これまでと、これから」の説明リール（マイクラ調。ガクチカ・ループと同じ作り方・デザイン）
python3 vu.py plan | still <shot> <t> | build   →  音は python3 mix_vu.py
登場：ユウ（VOICEUPを作っている大学生）・ボイ（マイクのマスコット）。店名・団体名は出さない。"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import g3d as G
from g3d import Camera, Rig, render, hexc
import characters as C
import ep1b as O
import ep1c as P
from engine import lerp, ease
import engine as E

W, H, FPS, SR = 1080, 1920, 30, 24000
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = f"{HERE}/out_vu"
BLACK, BOLD = O.BLACK, O.BOLD
YEL, GRN, RED = (255, 216, 77), (120, 220, 150), (255, 96, 86)
NAVY = (10, 14, 36)
PAD = 0.2
VO = {}


def vo(i):
    if i not in VO:
        with wave.open(f"{HERE}/voice/vu1/{i}.wav") as w:
            assert w.getframerate() == SR
            VO[i] = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return VO[i]


def L(i):
    return len(vo(i)) / SR


SPEAK = {"Y": ("ユウ", (110, 210, 140)), "B": ("ボイ", (240, 240, 236))}
TEXT = {
    "01": ("Y", "2か月で、自分以外の声は…|[4件]。"),
    "02": ("B", "…このまま続けて、|[意味ある]の？"),
    "03": ("Y", "ここまで、アプリを作って、|PR動画も出した。"),
    "04": ("Y", "4つのAIに相談したら、|答えは、[ほぼ同じ]だった。"),
    "05": ("B", "マッチングは、まだ早い。|まずは、[お店に絞れ]。"),
    "06": ("Y", "だから1月、地元のお店に、|[QRを1枚]置く。"),
    "07": ("Y", "お題は「あったらうれしいことは？」|[1か月だけ]、声を集める。"),
    "08": ("B", "それで、|[何が分かる]の？"),
    "09": ("Y", "お客さんは、声を出すか。|お店は、その声を[欲しがる]か。"),
    "10": ("Y", "そして、お店は、|[お金を払う]か。"),
    "11": ("B", "でも、声、|[来ないかも]よ？"),
    "12": ("Y", "だから、文字でもいい。お題も1つ。|目標は、[20件]。"),
    "13": ("B", "それって、|[Web制作と同じ]じゃない？"),
    "14": ("Y", "違う。何を直すかを、|[お客さんの声]で、お店が決める。"),
    "15": ("Y", "分かるのは、本当の声の数と、|[お店が払うか]どうか。"),
    "16": ("Y", "分からないのは、1店舗だけだと、|[たまたま]かもしれないこと。"),
    "17": ("B", "どっちに転んでも、|次にやることは、[はっきり]するね。"),
    "18": ("Y", "[2月の終わり]に、|続けるかを決める。"),
    "19": ("Y", "お店から、地域へ。そして、|[誰でも声を出せば叶う]場所へ。"),
    "20": ("B", "小さく試して、|[大きく叶える]。"),
}


def subtitle(img, sid):
    who, text = TEXT[sid]
    name, col = SPEAK[who]
    lines = text.split("|")
    d = ImageDraw.Draw(img)
    f, fn = O.F(BLACK, 72), O.F(BLACK, 40)
    y = 1470 - (len(lines) - 1) * 62
    nw = fn.getlength(name) + 40
    d.rounded_rectangle([540 - nw / 2, y - 78, 540 + nw / 2, y - 18], radius=30, fill=col)
    d.text((540 - nw / 2 + 20, y - 74), name, font=fn, fill=(20, 20, 30))
    for i, ln in enumerate(lines):
        ff = f
        while ff.getlength(ln.replace("[", "").replace("]", "")) > 1000:
            ff = O.F(BLACK, ff.size - 4)
        O.rich_line(d, 540, y + i * 88, ln, ff)


# ---------- ショット ----------
def seq(ids, start=0.4, gap=0.32, extra=None):
    out, t = [], start
    for i in ids:
        t += (extra or {}).get(i, 0)
        out.append((t, i))
        t += L(i) + gap
    return out, t


def plan():
    S = []
    ln, t = seq(["01", "02"], 0.25, extra={"02": 0.5})
    S.append(O.Shot("cold", t + 0.4, ln))
    S.append(O.Shot("title", 2.3))
    ln, t = seq(["03", "04", "05"], 0.5, extra={"05": 0.5})
    S.append(O.Shot("past", t + 0.7, ln))
    ln, t = seq(["06", "07"], 0.5, extra={"07": 0.3})
    S.append(O.Shot("shop", t + 0.7, ln))
    ln, t = seq(["08", "09", "10"], 0.5, extra={"10": 1.0})        # 「お金を払うか」の前に1秒止める
    s = O.Shot("why", t + 1.0, ln); s.hit = ln[2][0] + 0.05; S.append(s)
    ln, t = seq(["11", "12", "13", "14"], 0.5, extra={"13": 0.6})
    s = O.Shot("worry", t + 0.8, ln); s.half = ln[2][0] - 0.3; S.append(s)
    ln, t = seq(["15", "16", "17"], 0.5, extra={"17": 0.4})
    S.append(O.Shot("gain", t + 0.8, ln))
    ln, t = seq(["18", "19"], 0.5, extra={"19": 0.3})
    S.append(O.Shot("next", t + 1.0, ln))
    ln, t = seq(["20"], 0.6)
    s = O.Shot("end", t + 3.6, ln); s.hit = ln[0][0] + L("20") + 0.15; S.append(s)
    t = 0
    for s in S:
        s.dur += PAD
        n = int(round(s.dur * FPS)); s.start, s.dur = t, n / FPS; t += s.dur
    return S


SH = plan()


def speaking(s, t):
    cur = None
    for (t0, sid) in s.lines:
        if t0 <= t <= t0 + L(sid) + 0.15:
            cur = sid
    return cur


def at(s, i):
    return next(t0 for t0, j in s.lines if j == i)


# ---------- セット ----------
slab = P.slab


def room_set():
    S = []
    S += P.blocks(-1, 7, -2, 8, -1, 0, hexc("#9a7a58"), 0.05, 61)          # 木の床
    S += P.blocks(-1, 7, 8, 9, 0, 4, hexc("#e9ece6"), 0.025, 62)          # 奥の壁
    S += P.blocks(-2, -1, -2, 8, 0, 4, hexc("#e2e6df"), 0.025, 63)        # 左の壁
    S += P.blocks(7, 8, -2, 8, 0, 4, hexc("#e2e6df"), 0.025, 64)
    S.append(slab(0.4, 7.96, 1.3, 1.8, 0.05, 1.4, hexc("#1c2a4a"), glow=True))   # 夜の窓
    S.append(slab(2.0, 6.0, 0, 2.6, 0.9, 0.75, hexc("#7a5434")))           # 机
    S.append(slab(1.95, 5.95, 0.72, 2.7, 1.0, 0.06, hexc("#5e4028")))
    S.append(slab(2.8, 6.55, 0.78, 1.1, 0.08, 0.7, hexc("#20242c")))       # モニター
    S.append(slab(2.86, 6.52, 0.84, 0.98, 0.02, 0.58, hexc("#9fe0b4"), glow=True))
    S.append(slab(5.4, 7.2, 0, 0.6, 0.6, 0.5, hexc("#6a4a30")))            # 観葉植物
    S.append(slab(5.35, 7.15, 0.5, 0.7, 0.7, 1.0, hexc("#4a9a4a")))
    return S


def shop_set():
    S = []
    S += P.blocks(-1, 7, -2, 8, -1, 0, hexc("#b8a890"), 0.04, 71)          # 床
    S += P.blocks(-1, 7, 8, 9, 0, 4, hexc("#f2e6d2"), 0.025, 72)          # 奥の壁
    S += P.blocks(-2, -1, -2, 8, 0, 4, hexc("#eadcc6"), 0.025, 73)
    S += P.blocks(7, 8, -2, 8, 0, 4, hexc("#eadcc6"), 0.025, 74)
    S.append(slab(0.6, 7.95, 2.0, 3.6, 0.05, 1.3, hexc("#2c2a26")))         # メニューの黒板
    for k in range(4):
        S.append(slab(0.9, 7.9, 2.95 - k * 0.27, 1.6 + (k % 2) * 0.6, 0.02, 0.08, hexc("#f2efe6")))
    S.append(slab(0.4, 5.0, 0, 5.2, 1.0, 1.0, hexc("#8a5a34")))            # カウンター
    S.append(slab(0.35, 4.95, 0.98, 5.3, 1.1, 0.07, hexc("#6a4426")))
    S.append(slab(3.4, 5.2, 1.05, 0.55, 0.08, 0.75, hexc("#ffffff")))      # QRのポスター（立て札）
    S.append(slab(3.5, 5.17, 1.55, 0.35, 0.02, 0.35, hexc("#1a1a1a")))     # QR
    S.append(slab(3.56, 5.15, 1.61, 0.23, 0.02, 0.23, hexc("#ffffff")))
    S.append(slab(3.62, 5.14, 1.67, 0.11, 0.02, 0.11, hexc("#1a1a1a")))
    S.append(slab(3.46, 5.17, 1.18, 0.43, 0.02, 0.22, hexc("#2f6b3e")))    # 緑の帯（VOICEUP）
    S.append(slab(5.6, 6.8, 0, 0.7, 0.7, 0.5, hexc("#6a4a30")))
    S.append(slab(5.55, 6.75, 0.5, 0.8, 0.8, 1.1, hexc("#4a9a4a")))
    for x in (1.0, 2.2):                                                   # カウンターの上の器
        S.append(slab(x, 5.3, 1.05, 0.4, 0.4, 0.14, hexc("#f4f4f0")))
    return S


ROOM, SHOP = room_set(), shop_set()
BG_ROOM = E.sky((34, 44, 70), (70, 84, 110)).convert("RGB").resize((W * G.SS, H * G.SS))
BG_SHOP = E.sky((250, 236, 214), (255, 246, 232)).convert("RGB").resize((W * G.SS, H * G.SS))


def yu(pos=(3.3, 4.6, 0), yaw=0.0, expr="normal", **pose):
    r = Rig(C.YU, pos, yaw, tag="yu")
    r.set(armL=0.05, armR=0.05)
    r.set(**pose)
    r.expr = expr
    return r


def boi(t, pos, talk=False, scale=0.55, yaw=math.pi):
    return C.boi_boxes(pos, t, scale, yaw, talk)


_BG = {}


def blur_bg(key, boxes, cam, bg, dark=150, blur=10):
    if key not in _BG:
        img, _ = render(boxes, cam, bg)
        img = img.convert("RGBA").filter(ImageFilter.GaussianBlur(blur))
        img.alpha_composite(Image.new("RGBA", (W, H), NAVY + (dark,)))
        _BG[key] = img
    return _BG[key].copy()


# ---------- 文字の部品 ----------
def step(img, n, title, t):
    """上中央：STEPの札（Instagramの上の表示とかぶらないよう260pxから）"""
    a = min(1, t / 0.25)
    d = ImageDraw.Draw(img)
    f1, f2 = O.F(BLACK, 40), O.F(BLACK, 76)
    lab = f"STEP {n}"
    w1 = f1.getlength(lab) + 48
    d.rounded_rectangle([540 - w1 / 2, 262, 540 + w1 / 2, 322], radius=30, fill=(47, 107, 62, int(255 * a)))
    d.text((540 - w1 / 2 + 24, 266), lab, font=f1, fill=(255, 255, 255, int(255 * a)))
    E.paste_center(img, E.fit_text([title], 76, 1000, fill=(255, 255, 255), stroke=NAVY, sw=10), 540, 378, E.pop(t))


def card(img, y0, y1, a=1.0, fill=(255, 255, 255)):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([60, y0, 1020, y1], radius=40, fill=fill + (int(240 * a),))
    img.alpha_composite(lay)


def ctext(img, x, y, text, size, col=(20, 22, 30), path=None, anchor="l"):
    d = ImageDraw.Draw(img)
    f = O.F(path or BLACK, size)
    if anchor == "c":
        x -= f.getlength(text) / 2
    d.text((x, y), text, font=f, fill=col)
    return f.getlength(text)


def row(img, y, mark, mcol, text, t, size=52, col=(20, 22, 30)):
    if t <= 0:
        return
    a = min(1, t / 0.2)
    dx = int(40 * (1 - ease(a)))
    d = ImageDraw.Draw(img)
    d.ellipse([110 + dx, y + 4, 176 + dx, y + 70], fill=mcol)
    fm = O.F(BLACK, 44)
    d.text((143 + dx - fm.getlength(mark) / 2, y + 8), mark, font=fm, fill=(255, 255, 255))
    ctext(img, 200 + dx, y + 2, text, size, col)


def stamp(img, text, t, y=980, col=RED, size=96, rot=-6):
    if t <= 0:
        return
    k = min(1, t / 0.18)
    sc = 2.2 - 1.2 * ease(k)
    im = E.fit_text([text], size, 900, fill=col, stroke=(255, 255, 255), sw=12)
    im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    E.paste_center(img, im, 540, y, sc, min(1, k * 3))


# ---------- 1コマ ----------
def frame(s, t):
    n = s.name
    sid = speaking(s, t)
    u = ease(t / s.dur)
    if n == "cold":                                            # 夜の部屋：スマホを見るユウ
        k = yu((3.3, 5.0, 0), math.pi, "worry" if t > at(s, "01") + 1.2 else "normal", sit=True, armL=0.9, armR=0.9, head_pitch=0.25)
        cam = Camera((lerp(2.7, 2.85, u), lerp(1.7, 2.1, u), 1.75), (3.25, 5.0, 1.25), 48)
        phone = [slab(3.22, 4.5, 0.86, 0.15, 0.03, 0.26, hexc("#9fe0b4"), glow=True)]
        img, _ = render(ROOM + k.boxes() + phone + (boi(t, (2.75, 4.2, 1.6), sid == "02", 0.7) if t > at(s, "02") - 0.6 else []), cam, BG_ROOM)
        img = img.convert("RGBA")
        if t < at(s, "02") - 0.2:
            im = E.fit_text(["自分以外の声、", "4件。"], 130, 1000, fill=(255, 255, 255), stroke=NAVY, sw=14, hl={1: YEL})
            E.paste_center(img, im, 540, 520, E.pop(t))
    elif n == "title":
        img = blur_bg("title", ROOM + yu((3.3, 5.0, 0), math.pi, sit=True).boxes(), Camera((3.1, 2.6, 1.6), (3.3, 5.0, 1.2), 46), BG_ROOM, 120)
        E.paste_center(img, E.fit_text(["VOICEUP"], 170, 1000, fill=GRN, stroke=NAVY, sw=16), 540, 760, E.pop(t))
        E.paste_center(img, E.fit_text(["これまでと、", "これから"], 120, 1000, fill=(255, 255, 255), stroke=NAVY, sw=14, hl={1: YEL}), 540, 1010, E.pop(t - 0.3))
    elif n == "past":                                          # STEP1 これまで：年表のカード
        img = blur_bg("past", ROOM + yu((3.3, 5.0, 0), math.pi, sit=True).boxes(), Camera((3.1, 2.6, 1.6), (3.3, 5.0, 1.2), 46), BG_ROOM)
        step(img, 1, "ここまでの道のり", t)
        card(img, 470, 1250, min(1, t / 0.3))
        items = [("11月", "名前を決めて、アプリを公開", 0.3), ("12月", "PR動画と紹介ページ", at(s, "03") + 1.2),
                 ("12月", "4つのAIに、方向を相談", at(s, "04"))]
        for i, (m, txt, t0) in enumerate(items):
            if t > t0:
                a = min(1, (t - t0) / 0.2)
                y = 520 + i * 150
                d = ImageDraw.Draw(img)
                d.rounded_rectangle([100, y, 250, y + 84], radius=20, fill=(47, 107, 62))
                ctext(img, 175, y + 12, m, 50, (255, 255, 255), anchor="c")
                ctext(img, 280 + int(30 * (1 - a)), y + 14, txt, 48)
        stamp(img, "マッチングは、まだ早い", t - at(s, "05"), y=1050, size=84)
        if t > at(s, "05") - 0.4:
            img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (0, 0, 0, 0)))
    elif n == "shop":                                          # STEP2 これから：お店にQRを1枚
        c = Rig(C.LOCAL, (4.45, 4.0, 0), 0.6, tag="cus")
        c.set(armR=1.4 if t > 1.2 else 0.05, armL=0.05, head_pitch=0.2)
        c.expr = "smile" if t > at(s, "07") else "normal"
        k = yu((2.2, 3.5, 0), math.pi * 0.92, "smile")
        hand = [slab(4.2, 4.35, 1.25, 0.12, 0.02, 0.2, hexc("#9fe0b4"), glow=True)] if t > 1.2 else []
        cam = Camera((lerp(3.3, 3.2, u), lerp(-0.9, -0.5, u), 2.0), (3.2, 4.8, 1.2), 50)
        img, _ = render(SHOP + c.boxes() + k.boxes() + hand + boi(t, (2.85, 3.1, 1.95), sid is None, 0.7), cam, BG_SHOP)
        img = img.convert("RGBA")
        step(img, 2, "1月：お店で試す", t)
        if t > at(s, "07"):
            d = ImageDraw.Draw(img)
            q = "お題「あったらうれしいことは？」"
            f = O.F(BLACK, 50)
            w = f.getlength(q) + 60
            d.rounded_rectangle([540 - w / 2, 1180, 540 + w / 2, 1260], radius=40, fill=(47, 107, 62, 240))
            d.text((540 - w / 2 + 30, 1188), q, font=f, fill=(255, 255, 255))
    elif n == "why":                                           # STEP3 やる意味：確かめる3つ
        img = blur_bg("why", SHOP + boi(0, (3.0, 4.0, 1.6)), Camera((4.6, 1.4, 1.75), (3.4, 5.0, 1.3), 48), BG_SHOP)
        step(img, 3, "確かめる3つのこと", t)
        card(img, 470, 1200, min(1, t / 0.3))
        t9, t10 = at(s, "09"), at(s, "10")
        row(img, 520, "1", (47, 107, 62), "お客さんは、声を出す？", t - t9)
        row(img, 690, "2", (47, 107, 62), "お店は、声を欲しがる？", t - t9 - L("09") * 0.5)
        if t > s.hit:
            row(img, 860, "3", (214, 64, 54), "お店は、お金を払う？", t - s.hit, size=56, col=(190, 40, 34))
            if t - s.hit < 0.35:
                img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(160 * (1 - (t - s.hit) / 0.35)))))
        if t > s.hit + 0.8:
            E.paste_center(img, E.fit_text(["アプリを作り込んでも、分からないこと"], 44, 900, fill=(90, 96, 110), sw=0, stroke=(0, 0, 0)), 540, 1080, E.pop(t - s.hit - 0.8))
    elif n == "worry":                                         # STEP4 2つの不安
        img = blur_bg("worry", ROOM + yu((3.3, 5.0, 0), math.pi, sit=True).boxes(), Camera((3.1, 2.6, 1.6), (3.3, 5.0, 1.2), 46), BG_ROOM)
        step(img, 4, "2つの不安", t)
        for i, (q, a_, t0, t1) in enumerate((("声が、来ないかも", ["文字でもOK", "お題は1つだけ", "目標は20件"], at(s, "11"), at(s, "12")),
                                            ("Web制作と同じ？", ["何を直すかは", "お客さんの声で", "お店が決める"], at(s, "13"), at(s, "14")))):
            if t < t0:
                continue
            y0 = 470 + i * 400
            card(img, y0, y0 + 370, min(1, (t - t0) / 0.25))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([90, y0 + 24, 290, y0 + 92], radius=34, fill=(214, 64, 54))
            ctext(img, 190, y0 + 30, "不安", 46, (255, 255, 255), anchor="c")
            ctext(img, 320, y0 + 26, q, 58)
            if t > t1:
                for j, ln in enumerate(a_):
                    if t > t1 + 0.35 * j:
                        ctext(img, 130, y0 + 130 + j * 76, ("→ " if j == 0 else "　 ") + ln, 54, (47, 107, 62) if i == 0 or j == 1 else (20, 22, 30))
    elif n == "gain":                                          # STEP5 得られるもの・得られないもの
        img = blur_bg("gain", SHOP + boi(0, (3.0, 4.0, 1.6)), Camera((4.6, 1.4, 1.75), (3.4, 5.0, 1.3), 48), BG_SHOP)
        step(img, 5, "得られるもの・得られないもの", t)
        card(img, 470, 1260, min(1, t / 0.3))
        t15, t16 = at(s, "15"), at(s, "16")
        ctext(img, 110, 500, "得られる", 50, (47, 107, 62))
        row(img, 570, "○", (47, 107, 62), "本当の声の数", t - t15 - 0.3, 50)
        row(img, 660, "○", (47, 107, 62), "お店が払うかの答え", t - t15 - L("15") * 0.6, 50)
        row(img, 750, "○", (47, 107, 62), "Web提案の根拠", t - t15 - L("15") - 0.1, 50)
        if t > t16:
            ctext(img, 110, 860, "得られない", 50, (190, 40, 34))
        row(img, 930, "×", (214, 64, 54), "1店舗だけ＝たまたまかも", t - t16 - 0.3, 50)
        row(img, 1020, "×", (214, 64, 54), "付き合いで、甘い答えかも", t - t16 - L("16") * 0.7, 50)
        if t > at(s, "17"):
            stamp(img, "どっちでも、次が分かる", t - at(s, "17") - 0.4, y=1185, col=(47, 107, 62), size=64, rot=-3)
    elif n == "next":                                          # STEP6 その先：階段
        img = blur_bg("next", ROOM + yu((3.3, 5.0, 0), math.pi, sit=True).boxes(), Camera((3.1, 2.6, 1.6), (3.3, 5.0, 1.2), 46), BG_ROOM)
        step(img, 6, "その先の階段", t)
        if t > at(s, "18") - 0.1:
            d = ImageDraw.Draw(img)
            f = O.F(BLACK, 50)
            q = "2月末に、続けるかを決める"
            w = f.getlength(q) + 60
            d.rounded_rectangle([540 - w / 2, 470, 540 + w / 2, 550], radius=40, fill=(214, 64, 54))
            d.text((540 - w / 2 + 30, 478), q, font=f, fill=(255, 255, 255))
        st = [("1", "お店の声サービス", "今"), ("2", "地域・大学に広げる", ""), ("3", "ニーズを作り手へ", ""), ("4", "誰でも叶う場所", "ゴール")]
        t19 = at(s, "19")
        for i, (no, txt, tag) in enumerate(st):
            t0 = 0.3 + i * 0.25 if i == 0 else t19 + (i - 1) * L("19") / 3
            if t < t0:
                continue
            a = min(1, (t - t0) / 0.25)
            x0, y0 = 90 + i * 60, 1150 - i * 150 - int(30 * (1 - ease(a)))
            d = ImageDraw.Draw(img)
            col = (47, 107, 62) if i == 0 else (40, 60, 110) if i < 3 else (200, 150, 30)
            d.rounded_rectangle([x0, y0, x0 + 720, y0 + 120], radius=24, fill=col + (int(245 * a),))
            ctext(img, x0 + 30, y0 + 24, no, 64, (255, 255, 255))
            ctext(img, x0 + 100, y0 + 30, txt, 54, (255, 255, 255))
            if tag:
                ctext(img, x0 + 690 - O.F(BLACK, 36).getlength(tag), y0 + 40, tag, 36, YEL)
    elif n == "end":
        k = yu((3.0, 4.0, 0), math.pi, "smile", armR=2.5 if t > s.hit else 0.05)
        cam = Camera((lerp(2.6, 2.7, u), lerp(0.7, 1.1, u), 1.8), (3.25, 4.0, 1.4), 46)
        img, _ = render(ROOM + k.boxes() + boi(t, (3.45, 3.5, 1.9), sid == "20", 0.7), cam, BG_ROOM)
        img = img.convert("RGBA")
        if t > s.hit:
            k2 = min(1, (t - s.hit) / 0.22)
            if t - s.hit < 0.3:
                img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(170 * (1 - (t - s.hit) / 0.3)))))
            img.alpha_composite(Image.new("RGBA", (W, H), NAVY + (int(120 * k2),)))
            E.paste_center(img, E.fit_text(["小さく試して、"], 96, 1000, fill=(255, 255, 255), stroke=NAVY, sw=12), 540, 560, E.pop(t - s.hit))
            E.paste_center(img, E.fit_text(["大きく叶える。"], 120, 1000, fill=YEL, stroke=NAVY, sw=14), 540, 700, E.pop(t - s.hit - 0.25))
            E.paste_center(img, E.fit_text(["VOICEUP"], 110, 1000, fill=GRN, stroke=NAVY, sw=12), 540, 1180, E.pop(t - s.hit - 0.6))
            E.paste_center(img, E.fit_text(["1月、最初のお店で始めます"], 50, 1000, fill=(255, 255, 255), stroke=NAVY, sw=6), 540, 1300, E.pop(t - s.hit - 0.9))
    if sid and not (n == "end" and t > s.hit):
        subtitle(img, sid)
    return img


def render_shot(i):
    s = SH[i]
    n = int(round(s.dur * FPS))
    out = f"{OUT}/{i:02d}_{s.name}.mp4"
    tmp = out[:-4] + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(frame(s, k / FPS).convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)
    return out


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == "plan":
        for s in SH:
            print(s.name, round(s.start, 2), round(s.dur, 2), [(round(a, 2), b) for a, b in s.lines])
        print("total", round(sum(s.dur for s in SH), 2))
    elif sys.argv[1] == "still":
        s = next(x for x in SH if x.name == sys.argv[2])
        frame(s, float(sys.argv[3])).convert("RGB").save(f"{OUT}/still_{sys.argv[2]}_{sys.argv[3]}.png")
    elif sys.argv[1] == "build":
        import glob
        for f in glob.glob(f"{OUT}/[0-9][0-9]_*.mp4"):
            os.remove(f)
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(2) as ex:
            res = list(ex.map(render_shot, range(len(SH))))
        open(f"{OUT}/list.txt", "w").write("".join(f"file '{o}'\n" for o in res))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/video.mp4"], check=True)
        print("video", round(sum(s.dur for s in SH), 2))
