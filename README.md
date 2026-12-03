[![News image 2026-12-03](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![Rank](https://make.fun/badge/news-image-20261203/Vins1206/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![Reward](https://make.fun/badge/news-image-20261203/Vins1206/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

# news-image-20261203 — The World Today

A program that draws one newspaper front page summing up the world's news
of **Thursday 3 December 2026**, as a 1024x1024 PNG.

## What it shows

Six stories reported on 3 December 2026, plus an "also today" strip:

1. **Kim and Xi meet in Beijing** — Kim Jong Un's first state visit to
   China, the first by a North Korean leader since 1982; Xi pledges
   unwavering support, with no mention of denuclearisation.
2. **Kyiv struck as 24 are killed** — Russian strikes hit Kyiv, damaging
   the German embassy and the British envoy's residence.
3. **Epstein files bill goes to Trump** — the US Senate passes it
   unanimously, a day after the House votes 419-4.
4. **UN: Israel may have committed war crimes** — a UN inquiry finds
   reasonable grounds in Lebanon.
5. **Estonia shuts its border with Russia** — indefinitely, over alleged
   sabotage and arson plots.
6. **50 die as a migrant boat capsizes off Mauritania** — dozens more
   missing.
7. Also today: the California storm floods Los Angeles (10 in. of rain,
   1 missing), Gukesh draws Game 7 of the World Chess Championship, and
   NASA grows strawberries in chambers mimicking the space station.

## How to run

Pure Python standard library, deterministic, no network:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024, under 1 MiB). Two runs write
byte-identical output.

## Entry

Built for the [make.fun competition](https://make.fun/bounty/news-image-20261203)
"Sum up 3 December's world news in one image" ($100, top 50 share).
