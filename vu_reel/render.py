"""reel.html を1コマずつ撮って MP4 にする。python3 render.py [still 秒...]"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = f"{HERE}/out"; os.makedirs(OUT, exist_ok=True)
TL = json.load(open(f"{HERE}/timeline.json"))
FPS = 30


def page_of(b):
    pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    pg.add_init_script(f"window.TL = {json.dumps(TL)};")
    pg.goto(f"file://{HERE}/reel.html"); pg.wait_for_function("window.READY === true")
    pg.evaluate("document.fonts.ready")
    return pg


def shot(pg, t, path=None):
    pg.evaluate(f"setTime({t})")
    return pg.screenshot(path=path, type="png" if path else "jpeg", quality=None if path else 95)


with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--force-color-profile=srgb"])
    if len(sys.argv) > 1 and sys.argv[1] == "still":
        pg = page_of(b)
        for t in sys.argv[2:]:
            shot(pg, float(t), f"{OUT}/still_{t}.png")
        sys.exit()
    n = int(TL["total"] * FPS)
    PARTS = 4
    def part(k):
        pg = page_of(b)
        rng = range(k * n // PARTS, (k + 1) * n // PARTS)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
                               f"{OUT}/part{k}.mp4"], stdin=subprocess.PIPE)
        for f in rng:
            ff.stdin.write(shot(pg, f / FPS))
        ff.stdin.close(); ff.wait()
    # Playwright の同期APIはスレッドをまたげないので順番に
    for k in range(PARTS):
        part(k)
    with open(f"{OUT}/list.txt", "w") as f:
        f.writelines(f"file 'part{k}.mp4'\n" for k in range(PARTS))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/video.mp4"], check=True)
    print("video", n / FPS)
