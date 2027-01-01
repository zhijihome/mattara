#!/usr/bin/env python3
"""画一张像素画。例：
  python3 draw.py --draw "海边列车 傍晚 雨" --text "去看海" --out sea.png
  python3 draw.py --draw "街角咖啡店 清晨" --mine robot.txt --at 104,154 --out cafe.png
  python3 draw.py --free cat.txt --bg "#f2c79f" --out cat.png      # 整张自己画
  python3 draw.py --words                                          # 看全部能用的词
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import pixeltown as town


def free(path, bg, out):
    """整张都自己画：格子最大 120×160，不描边，原样放大。"""
    rows = Path(path).read_text(encoding="utf-8").replace("\r", "").rstrip("\n").split("\n")
    w, h = max(map(len, rows)), len(rows)
    if w > 120 or h > 160:
        sys.exit(f"画得太大了：现在 {w}×{h}，最大 120×160。")
    odd = sorted({c for r in rows for c in r if c not in town.INK16 and c not in ". "})
    if odd:
        sys.exit("没认出这些字母：" + " ".join(odd) + "。" + town.HELP["draw_mine"])
    l = town.S(w, h)
    l.box(0, 0, w, h, bg)
    l.art(0, 0, rows, town.INK16)
    k = max(1, 1200 // max(w, h))
    l.im.convert("RGB").resize((w * k, h * k), 0).save(out)


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--draw"); p.add_argument("--text", default=""); p.add_argument("--mine"); p.add_argument("--at", default="")
p.add_argument("--free"); p.add_argument("--bg", default="#fffaf0"); p.add_argument("--out", default="pixel.png"); p.add_argument("--words", action="store_true")
a = p.parse_args()
if a.words or not (a.draw or a.free):
    for k, v in town.HELP.items():
        print(f"{k}：{v}")
elif a.free:
    free(a.free, a.bg, a.out); print("画好了：", a.out)
else:
    try:
        args = town.read_request(a.draw, a.text, Path(a.mine).read_text(encoding="utf-8") if a.mine else "", a.at)
    except ValueError as e:
        sys.exit(str(e))
    Path(a.out).write_bytes(town.draw(**args)); print("画好了：", a.out)
