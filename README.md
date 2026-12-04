# THE WORLD TODAY — Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Melissaa-source-droid/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Melissaa-source-droid/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-image newspaper front page summing up the world's news of
Friday 4 December 2026 — six stories, one day.

## The six stories

1. **Lead — Tech, Washington:** Senate grills NVIDIA chief Jensen Huang
   over AI chips smuggled into China.
2. **America:** Trump signs 63 pardons, the largest clemency batch of
   his second term.
3. **Australia:** Sydney swelters at 39C in the first major heatwave
   of the summer.
4. **Africa:** UN aid house hit by a drone strike in Nyala, Sudan;
   nobody hurt.
5. **Business:** Woolworths found to have misled shoppers with
   discounts off artificially high prices.
6. **Sport:** Game 9 today in Geneva — Sindarov leads Gukesh 5-3 in
   the world title match.

Each story was checked against at least two independent reports.

## How it is made

`main.py` is pure Python 3 standard library: it draws the whole page
with its own 5x7 bitmap font and small pictograms, encodes the PNG
by hand (zlib is stdlib), and writes `out/entry.png`. No network,
no third-party packages, deterministic output.

Run it:

```
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
