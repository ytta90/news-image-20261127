# The World in One Day — 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/ytta90/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard)
[![reward](https://make.fun/badge/news-image-20261127/ytta90/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

A program that draws one image summing up the world's news of Friday 27 November 2026: a newspaper front page led by the Mount Mayon eruption in the Philippines, with four more stories below the fold and a ticker of the rest of the day.

Run it locally:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`main.py` (Python 3.13, standard library only) runs `render.py`, which paints the 1024x1024 image with a small built-in bitmap font and writes a deterministic PNG to `entry.png`. Run it twice and the bytes are identical. The committed `entry.png` is the image this program produces.

Bounty: [news-image-20261127 on make.fun](https://make.fun/bounty/news-image-20261127)
