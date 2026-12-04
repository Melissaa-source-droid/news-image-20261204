# THE WORLD TODAY — Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Melissaa-source-droid/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Melissaa-source-droid/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A 1024x1024 newspaper front page summing up 4 December 2026's world
news, drawn by a pure-stdlib Python program (`main.py`: hand-written PNG
encoder + 5x7 bitmap font; no network, no PIL). Runs twice, byte-identical.

Run: `MAKEFUN_OUTPUT_DIR=out python3 main.py` → `out/entry.png`
(21,245 bytes, 1024x1024, sha256
d1e603a7e7c635f9bcb5d977ecee120b7bbbc689d2685d3add2a184e47551872,
verified identical across two runs).

## The six stories (each checked against at least two independent reports)

1. **LEAD — Senate grills Nvidia chief.** Jensen Huang tells senators
   AI chips were smuggled into China and apologises over an affair
   with alleged Chinese spy Alice Huang; lawmakers press him on China
   ties and on Trump's move to keep him as chief executive.
   Sources: Reuters, BBC, Al Jazeera.
2. **America — Trump signs 63 pardons.** Largest clemency batch of his
   second term: drug cases and Clean Air Act violations; three
   prisoners freed. Sources: AP, USA Today, New York Post.
3. **Australia — Sydney swelters at 39C.** First major heatwave of the
   summer hits the south-east; total fire bans across Sydney and the
   Blue Mountains. Sources: Reuters.
4. **Africa — UN: aid house hit in Sudan.** A drone strikes a
   humanitarian guesthouse in Nyala with UN staff inside; nobody
   hurt, and Secretary-General Guterres says he is "appalled".
   Sources: UN News, Al Jazeera, AFP.
5. **Business — Woolworths "misled shoppers".** An Australian court
   finds the supermarket advertised discounts off artificially high
   regular prices. Sources: Reuters.
6. **Sport — Game 9 today in Geneva.** Sindarov leads Gukesh 5-3 with
   six games left in the World Chess Championship; the challenger
   needs 2.5 points for the crown. Sources: ChessBase, Lichess,
   Chess.com.

## Build notes

- Kit: official make.fun kit for news-image-20261204, downloaded
  4 Dec 2026. Kit init anchor: `makefun anchor
  eed208dfc7555469b27410a1f239cf654270df08 round 34514978`.
- The kit CLI needed the Node 24 undici preload
  (`fix-dispatcher-preload.mjs`) — same workaround as the 29 Nov entry,
  not a kit security flag. No other kit anomalies.
- Revision pass: after the first render, fixed the "39C" label colliding
  with the thermometer bulb, the "NYALA" label overlapping the
  guesthouse, the pardon "63" and pen crossing the document, the
  trolley basket shape, the "$ALE" tag (now "SALE"), the chip columns
  and the seal under the chip; replaced an inline `__import__('math')`
  with a top-level import; re-ran and re-verified determinism.

## Contest

make.fun `news-image-20261204` — "Sum up 4 December's world news in one
image", program/v1, $100 pot, entries close 2026-12-06T00:00Z.
