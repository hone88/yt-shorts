"""31本目 VOICEUP 第2版（台本 20261207）。12/2 ゆうき「もっと面白く納得感のある台本に／“あーこれ欲しい”の瞬間とそこからの流れ／最後にアカウント→ハイライトの画面を足す」。
流れ：あるある（布団・シャワー・通学路で浮かぶ）→スマホの通知で消える→もしも→声で残る→同じ人がいた→「3000円なら買う」→作る理由になる→本当に作った→左下のアカウント→ハイライト→開く→ループ
使い方: python3 voiceup2_voxel.py stills k:t,... out.png / python3 voiceup2_voxel.py 0,2,4"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voxel import particles, ease, C, f32
import story_voxel as SV
from story_voxel import H_, HEAD, aim, shoot, crowd, FY, font, P_FRIEND
from elevator_voxel import put
from kaguya2_voxel import cut, lerp
import oyster_voxel as OV          # お風呂のセット（bath）を登録
import voiceup_voxel as V
from voiceup_voxel import me, cat, bulb, phone_in_hand, mic, heart_particles, sparks, bedroom, panel, keys, url_corner, \
    BEDX, BEDZ, BEDY, CATX, CATZ, NIGHT, COOL, PY0, PY1

W, H, FPS = SV.W, SV.H, SV.FPS
LINES = ["あ、これほしい、っておもったこと、さんびょうごに、おぼえてる？",
         "シャワーちゅうに、すごいアイデア。",
         "あるいてるときにも。",
         "ねこをなでてるときも。このしゅんかんをとれる、カメラがほしい。",
         "なのに、スマホをひらいて、つうちをみたら、わすれてる。",
         "もしも、うかんだしゅんかんに、はなすだけでのこせたら？",
         "マイクをおして、はなすだけ。もじになって、のこる。",
         "すると、しらないだれかが、わかる。おなじことを、おもってたひとがいた。",
         "へんしんには、わたしも、こうしたら？、そして、さんぜんえんなら、かう。",
         "つくるひとにとっては、それが、つくるりゆうになる。",
         "これ、このどうがをつくってるだいがくせいが、ほんとうにつくった、ボイスアップ。",
         "ひだりしたのアカウントの、ハイライトからひらける。とうろくなしで、むりょう。",
         "あなたの、あ、これほしい、さんびょうごも、おぼえてる？"]
_est = [len(s) * 0.135 + 0.3 for s in LINES]
CLIPS = [round(x * 1.05, 1) for x in _est]
SV.CLIPS = CLIPS
V.CLIPS = CLIPS
G = (34, 139, 84)


def walker_bulb(t):
    x, z = 60, 30 + 6 * t
    h = HEAD(x, FY, z)
    return [me(x, z, f=1, step=t * 1.4, face="笑顔"), bulb(h[0], h[1] + 4, h[2], 1.0)], h


def shower(t):
    def fx(img, depth, cam, tgt, fov):
        rg = np.random.default_rng(8); n = 120
        ph = (rg.random(n) + t * 1.6) % 1
        p = np.stack([48 + rg.uniform(-5, 5, n), FY + 52 - ph * 40, 68 + rg.uniform(-5, 5, n)], 1)
        particles(img, depth, cam, tgt, fov, p, np.tile(C(0.9, 1.2, 1.5), (n, 1)), 0.7)
    return fx


def both(*fs):
    def fx(*a):
        for f in fs:
            f(*a)
    return fx


def notif(t, x, y, z):
    """スマホのまわりに赤い通知の点がポンポン出る"""
    def fx(img, depth, cam, tgt, fov):
        n = 8
        k = int(min(n, t * 6))
        if k == 0:
            return
        rg = np.random.default_rng(9)
        p = np.stack([x + rg.uniform(-10, 10, n), y + rg.uniform(0, 14, n), z + rg.uniform(-3, 3, n)], 1)[:k]
        particles(img, depth, cam, tgt, fov, p, np.tile(C(2.0, 0.25, 0.25), (k, 1)), 1.6)
    return fx


# ---------------------------------------------------------------- 「アカウント→ハイライト→開く」の作り画面
def _ui_reel(u):
    im = Image.new("RGB", (1080, 613), (18, 18, 20)); d = ImageDraw.Draw(im)
    for y in range(0, 613, 4):
        d.line([(0, y), (1080, y)], fill=(30 + y // 20, 40 + y // 30, 60 + y // 25))
    d.text((70, 330), "もしも、ふと思いついた「欲しい」を…", font=font(38), fill=(235, 235, 240))
    cx, cy = 110, 450
    d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], fill=(250, 200, 40)); d.text((cx, cy), "もしも", font=font(26), fill=(40, 30, 10), anchor="mm")
    d.text((180, cy), "moshimono_tsuzuki", font=font(40), fill="white", anchor="lm")
    d.rounded_rectangle([600, cy - 30, 740, cy + 30], radius=14, outline="white", width=3); d.text((670, cy), "フォロー", font=font(30), fill="white", anchor="mm")
    for i, yy in enumerate((120, 240, 360)):
        d.ellipse([990 - 26, yy - 26, 990 + 26, yy + 26], outline="white", width=5)
    return im, (cx, cy)


def _ui_profile(u):
    im = Image.new("RGB", (1080, 613), (255, 255, 255)); d = ImageDraw.Draw(im)
    d.ellipse([60, 60, 240, 240], fill=(250, 200, 40)); d.text((150, 150), "もしも", font=font(46), fill=(40, 30, 10), anchor="mm")
    d.text((290, 110), "もしもの続き", font=font(48), fill=(20, 20, 24))
    d.text((290, 180), "毎日の「もしも」をマイクラ風で", font=font(32), fill=(90, 90, 96))
    hs = [("VOICEUP", True), ("もしも", False), ("つくり方", False)]
    for i, (lab, on) in enumerate(hs):
        cx, cy = 150 + i * 220, 400
        d.ellipse([cx - 78, cy - 78, cx + 78, cy + 78], outline=(200, 200, 205), width=4)
        if on:
            d.ellipse([cx - 68, cy - 68, cx + 68, cy + 68], fill=G)
            d.rounded_rectangle([cx - 14, cy - 40, cx + 14, cy + 8], radius=14, fill="white")
            d.arc([cx - 30, cy - 18, cx + 30, cy + 26], 0, 180, fill="white", width=6)
            d.rectangle([cx - 3, cy + 26, cx + 3, cy + 40], fill="white")
        else:
            d.ellipse([cx - 68, cy - 68, cx + 68, cy + 68], fill=(235, 235, 238))
        d.text((cx, cy + 110), lab, font=font(30), fill=(30, 30, 34), anchor="mm")
    return im, (150, 400)


def _ui_story(u):
    src = Image.open(os.path.join(V.ASSET, "story3.png")).convert("RGB")
    im = src.crop((0, 420, 1080, 1033)); d = ImageDraw.Draw(im)
    y0 = 820 - 420
    d.rounded_rectangle([250, y0 - 10, 830, y0 + 290], radius=40, fill=(246, 248, 246))
    d.rounded_rectangle([300, y0 + 70, 780, y0 + 190], radius=60, fill="white", outline=(220, 220, 225), width=3)
    d.text((540, y0 + 130), "VOICEUPを開く", font=font(46), fill=(40, 110, 230), anchor="mm")
    return im, (540, y0 + 130)


def _tap(im, xy, s):
    if s <= 0:
        return im
    im = im.convert("RGBA"); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    r = 34 + 30 * s
    d.ellipse([xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r], fill=(120, 120, 130, int(150 * (1 - s * 0.6))), outline=(255, 255, 255, 230), width=5)
    return Image.alpha_composite(im, lay).convert("RGB")


def panel_pil(img, crop):
    """作り画面（1080×613）を、画面収録と同じ見た目でパネルに入れる"""
    tmp = os.path.join(V.ASSET, '..', '..', '..', '..', 'moshimo_tools', '_ui_tmp')
    ph = PY1 - PY0; ch = crop.height
    pw = min(1000, int(1080 * ph / ch))
    crop = crop.resize((pw, int(ch * pw / 1080)), Image.LANCZOS)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    x0 = (W - pw) // 2; yy = PY0 + (ph - crop.height) // 2
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.rounded_rectangle([x0 - 14, yy - 4, x0 + pw + 14, yy + crop.height + 24], radius=42, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); im = Image.alpha_composite(im, sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0 - 14, yy - 14, x0 + pw + 14, yy + crop.height + 14], radius=40, fill=(25, 27, 32, 255))
    mask = Image.new("L", crop.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, crop.width, crop.height], radius=28, fill=255)
    im.paste(crop, (x0, yy), mask)
    return np.asarray(im.convert("RGB")).astype(f32) / 255


def ig_flow(img, t, T):
    """0〜28%：リールの左下のアカウントをタップ／28〜55%：ハイライト VOICEUP をタップ／55〜78%：リンクをタップ／78%〜：開く"""
    u = t / T
    if u < 0.28:
        ui, p = _ui_reel(u); s = np.clip((u - 0.14) / 0.12, 0, 1)
        return panel_pil(img, _tap(ui, p, s))
    if u < 0.55:
        ui, p = _ui_profile(u); s = np.clip((u - 0.42) / 0.12, 0, 1)
        return panel_pil(img, _tap(ui, p, s))
    if u < 0.78:
        ui, p = _ui_story(u); s = np.clip((u - 0.66) / 0.1, 0, 1)
        return panel_pil(img, _tap(ui, p, s))
    return panel(img, "04_open.mp4", 0.8 + (u - 0.78) / 0.22 * 2.4, 420)


# ---------------------------------------------------------------- 場面
def frame(k, t):
    T = CLIPS[k]; u = t / T
    h = HEAD(BEDX + 4, BEDY, BEDZ, sit=True)
    if k == 0:   # 光る電球 → スマホの光ではじけて消える（結果を先に）→ 引き
        c_, uu = cut(t, T, [0.5])
        if c_ == 0:
            cam, tgt, fov = aim(h, -1, 24 - 3 * uu, 0.35, 6, 44)
            s = 1.0 if uu < 0.55 else max(0.0, 1 - (uu - 0.55) * 4)
            return bedroom(t, cam, (tgt[0], tgt[1] + 6, tgt[2]), fov, bulb_s=s, phone=uu > 0.45, face="笑顔" if uu < 0.55 else "驚き",
                           fx=sparks(max(0, uu - 0.55) * 2, h[0], h[1] + 4, h[2]) if uu > 0.55 else None)
        cam = lerp((50, 40, 10), (44, 34, 18), ease(uu)); tgt = (16, FY + 14, 56)
        return bedroom(t, cam, tgt, 52, bulb_s=0.0, phone=True, face="ふつう")
    if k == 1:   # シャワー（水色）
        hh = HEAD(48, FY + 4, 68)
        cam = lerp((48, FY + 40, 30), (46, FY + 36, 38), ease(u)); tgt = (48, FY + 30, 68)
        return shoot("bath", cam, tgt, 50, [me(48, 68, f=-1, fy=FY + 4, face="笑顔"), bulb(hh[0], hh[1] + 4, hh[2], 1.0)], t=t, fx=shower(t))
    if k == 2:   # 通学路を歩く（昼）
        ds, hh = walker_bulb(t)
        dr, _ = crowd(6, 4, 34, 86, 10, 130, t)
        cam = (40 + 4 * u, hh[1] + 4, hh[2] + 34); tgt = (hh[0], hh[1] - 6, hh[2])
        return shoot("street", cam, tgt, 50, dr + ds, t=t)
    if k == 3:   # 猫をなでる → 「小さいカメラが欲しい」
        c_, uu = cut(t, T, [0.45])
        if c_ == 0:
            ch = (CATX, BEDY + 8, CATZ - 5)
            cam = lerp((CATX + 4, BEDY + 12, CATZ - 30), (CATX + 2, BEDY + 10, CATZ - 22), ease(uu))
            return bedroom(t, cam, ch, 44, bulb_s=1.0, grade=(1.08, 0.98, 0.85))
        cam, tgt, fov = aim(h, -1, 28 - 3 * uu, -0.4, 4, 46)
        return bedroom(t, cam, tgt, fov, bulb_s=1.0 + 0.15 * math.sin(t * 8), face="笑顔", grade=(1.08, 0.98, 0.85))
    if k == 4:   # スマホ → 通知が次々 → 電球が消える（青）
        c_, uu = cut(t, T, [0.4])
        if c_ == 0:
            cam = (BEDX + 4, BEDY + 18, BEDZ - 30); tgt = (BEDX + 4, BEDY + 16, BEDZ - 12)
            return bedroom(t, cam, tgt, 40, bulb_s=1.0, phone=True, grade=(0.9, 0.95, 1.15), fx=notif(uu * T * 0.4, BEDX + 4, BEDY + 14, BEDZ - 13))
        cam, tgt, fov = aim(h, -1, 22 - 2 * uu, 0.0, 0, 44)
        return bedroom(t, cam, tgt, fov, bulb_s=max(0.0, 1 - uu * 3), phone=True, face="驚き", grade=COOL, vign=0.6,
                       fx=sparks(uu * 1.5, h[0], h[1] + 4, h[2]))
    if k == 5:   # もしも：緑の空間にマイク
        s = ease(min(1, u * 1.8))
        cam = lerp((40, 30, -30), (40, 34, -14), ease(u)); tgt = (40, 30, 40)
        img = shoot("void", cam, tgt, 50, [mic(40, 30, 40, 0.3 + 0.9 * s)], t=t)
        return np.clip(img + max(0.0, 1 - u * 5) * 0.8, 0, 1)
    if k == 6:   # 01：話すだけで残る
        cam, tgt, fov = aim(h, -1, 30 - 4 * u, 0.5, 6, 50)
        img = bedroom(t, cam, tgt, fov, phone=True, face="笑顔", grade=NIGHT, vign=0.5)
        st = 1.0 + u * 8.4
        cy = keys([(1.0, 830), (5.2, 830), (5.8, 1250), (6.8, 1250), (7.3, 1170), (9.4, 1170)], st)
        return panel(img, "01_post.mp4", st, cy)
    if k == 7:   # 02：昼のキャンパス＋わかる 2→3
        dr, _ = crowd(6, 9, 20, 120, 20, 120, t)
        cam = lerp((40, 40, 0), (50, 36, 10), ease(u)); tgt = (70, FY + 18, 60)
        img = shoot("field", cam, tgt, 54, dr + [me(70, 50 + 5 * t, f=1, step=t * 1.4)], t=t, fx=heart_particles(t, 70, FY + 30, 60))
        return panel(img, "02_wakaru.mp4", 2.0 + u * 5.6, 1590)
    if k == 8:   # 03：夕方の電車で返信（3000円なら買う）
        sh_ = HEAD(60, FY, 8, sit=True)
        cam, tgt, fov = aim(sh_, 1, 26 - 3 * u, 0.6, 4, 52, 0.32)
        img = shoot("train", cam, tgt, fov, [me(60, 8, f=1, sit=True, arms="front", face="笑顔")], t=t)
        st = 1.5 + u * 7.2
        return panel(img, "03_thread.mp4", st, keys([(1.5, 760), (4.0, 1050), (6.5, 1330), (8.7, 1330)], st))
    if k == 9:   # 工房：作る人（想像）
        c_, uu = cut(t, T, [0.5])
        def cam_part(c, m):
            put(c, m, 42, 46, FY + 16, FY + 19, 46, 49, (0.15, 0.15, 0.18), 1, 0.0)
            put(c, m, 43, 45, FY + 17, FY + 18, 45, 46, (0.4, 0.7, 1.2), 4, 0.0)
        ds = [H_(cx=45, fy=FY, cz=60, P=P_FRIEND, f=-1, face="決意", arms="front"), cam_part]
        if c_ == 0:
            cam = lerp((80, 44, 10), (72, 40, 18), ease(uu)); tgt = (45, FY + 18, 52)
            return shoot("workshop", cam, tgt, 50, ds, t=t, fx=heart_particles(t, 45, FY + 26, 52, 30))
        cam = (45 + 4 * uu, FY + 24, 34); tgt = (44, FY + 17, 47)
        return shoot("workshop", cam, tgt, 40, ds, t=t)
    if k == 10:  # 本当に作った：夜の机＋04
        c_, uu = cut(t, T, [0.45])
        ds = [me(64, 52, f=1, face="笑顔"), cat(54, FY + 16, 62, f=-1, t=t)]
        if c_ == 0:
            cam = lerp((30, 46, 20), (36, 40, 24), ease(uu)); tgt = (62, FY + 18, 62)
        else:
            cam = (40 + 3 * uu, FY + 34, 46); tgt = (64, FY + 26, 56)
        img = shoot("room1", cam, tgt, 50, ds, t=t, grade=(0.8, 0.8, 1.0), vign=0.5)
        return panel(img, "04_open.mp4", min(3.2, 1.2 + u * 2.0), 420)
    if k == 11:  # 左下のアカウント → ハイライト → 開く（昼の部屋・明るい）
        cam = lerp((44, 34, 18), (50, 40, 10), ease(u)); tgt = (16, FY + 14, 56)
        img = bedroom(t, cam, tgt, 52, phone=True, face="笑顔", grade=(1.05, 1.02, 0.98), vign=0.2)
        return url_corner(ig_flow(img, t, T), 1.0) if u > 0.78 else ig_flow(img, t, T)
    if k == 12:  # ループ：最初の部屋、電球がまた光る
        cam, tgt, fov = aim(h, -1, 26 - 2 * u, 0.35, 6, 44)
        return bedroom(t, cam, (tgt[0], tgt[1] + 6, tgt[2]), fov, bulb_s=min(1.0, u * 2), face="笑顔")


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
        os.makedirs('clips_voiceup2', exist_ok=True)
        for k in [int(x) for x in sys.argv[1].split(',')]:
            render_clip(k, f'clips_voiceup2/{k + 1:02d}.mp4')
