"""VOICEUP説明リール（説明会リール形式）のタイミング。声の長さから場面の開始・セリフの開始を決める。"""
import json, os, wave

HERE = os.path.dirname(os.path.abspath(__file__))
VO = f"{HERE}/voice/vu2"

# (場面, セリフ, 最初の間, セリフ前の追加の間 {id: 秒}, 最後の余白)
SCENES = [
    ("hook", ["01"], 0.35, {}, 0.45),
    ("doubt", ["02"], 0.3, {}, 0.5),
    ("past", ["03", "04"], 0.45, {}, 0.5),
    ("ai", ["05"], 0.4, {}, 0.6),
    ("shop", ["06", "07"], 0.45, {}, 0.6),
    ("check", ["08", "09"], 0.45, {"09": 1.0}, 0.9),
    ("price", ["10", "11"], 0.45, {}, 0.7),
    ("why", ["12", "13"], 0.4, {}, 0.7),
    ("gain", ["14", "15"], 0.45, {}, 0.7),
    ("next", ["16", "17"], 0.45, {}, 0.8),
    ("end", ["18"], 0.5, {}, 3.4),
]
GAP = 0.3


def L(i):
    with wave.open(f"{VO}/{i}.wav") as w:
        return w.getnframes() / w.getframerate()


def plan():
    t = 0.0
    scenes, lines = [], {}
    for name, ids, lead, extra, tail in SCENES:
        s0 = t
        c = t + lead
        for k, i in enumerate(ids):
            if k:
                c += GAP
            c += extra.get(i, 0)
            lines[i] = {"t": round(c, 3), "d": round(L(i), 3)}
            c += L(i)
        t = c + tail
        scenes.append({"name": name, "start": round(s0, 3), "end": round(t, 3)})
    return {"scenes": scenes, "lines": lines, "total": round(t, 3)}


if __name__ == "__main__":
    tl = plan()
    json.dump(tl, open(f"{HERE}/timeline.json", "w"), ensure_ascii=False, indent=1)
    for s in tl["scenes"]:
        print(s["name"], s["start"], s["end"])
    print("total", tl["total"])
