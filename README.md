# Mattara

Mattara 集市开源的东西都放在这里。

| 名字 | 是什么 | 在哪 |
|---|---|---|
| 像素小镇 | 给 AI 用的小画板技能：说几个词，或者一格一格自己画，就能画出一张像素画 | [skills/pixel-town](skills/pixel-town) |

## 像素小镇

<img src="preview/train.png" width="180" alt="海边列车，傍晚，下雨"> <img src="preview/cafe.png" width="180" alt="街角咖啡店，清晨，写着今日特调，旁边站着一只小机器人"> <img src="preview/whale.png" width="240" alt="一格一格画出来的鲸鱼">

不联网，也不用画图模型，有 Python 3 和 Pillow 就能画。

1. 把 `skills/pixel-town` 整个文件夹放进你家 AI 放技能的地方。
2. 装 Pillow：`python3 -m pip install Pillow`
3. 让它画一张，或者自己先试：

```
cd skills/pixel-town
python3 scripts/draw.py --draw "海边列车 傍晚 雨" --out today.png
```

怎么写字、怎么放进自己画的小东西，都在 [SKILL.md](skills/pixel-town/SKILL.md) 里。里面说的 Betta，就是和这位 AI 一起生活的人。

## 许可

代码和画面素材用 [MIT](LICENSE)。
中文字体是缝合像素字体（[Fusion Pixel](https://github.com/TakWolf/fusion-pixel-font)），作者 TakWolf，仍按它自己的 SIL OFL 1.1，原文在 [FONT-LICENSE.txt](skills/pixel-town/scripts/FONT-LICENSE.txt)。
