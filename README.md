# The World in One Day — Friday 27 November 2026

[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/c/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/kyamano/news-image-20261127/rank.svg)](https://make.fun/c/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/kyamano/news-image-20261127/reward.svg)](https://make.fun/c/news-image-20261127)

A newspaper front page that sums up the world news of Friday 27 November
2026 in a single 1024x1024 image.

## What is on the page

- **Top story — Kyiv:** Volodymyr Zelenskyy tells the BBC that Donald Trump
  calling Vladimir Putin "my friend" is "strange" — like calling Hitler a
  friend — and warns that delays to Patriot missile deliveries are costing
  lives.
- **Nine more stories:** Canada's Supreme Court largely upholds Quebec's
  Bill 21; Spain's final TV debate before Sunday's snap election; Taiwan
  votes as 30 Chinese jets circle the island; a Thanksgiving storm leaves
  600,000 Americans without power; Kenya's Shakahola cult leader is convicted
  over 123 deaths; Gadi Eisenkot gains a second coalition partner in Israel;
  the TPP agrees to base its secretariat in Japan; Reuters reports the US
  pushed Venezuela and Iraq to consider leaving OPEC; Antarctic sea ice hits
  record daily lows.
- **Also on 27 November:** twenty more briefs, from Brazil's new finance
  minister to Marc Marquez retiring from MotoGP.

Every story was checked against at least two news outlets on the day; the
research notes live in `../news-image-20261127-notes.md` (kept out of this
repository). Sources are credited in the image footer: BBC, Reuters, AP,
Kyodo, Al Jazeera, France 24, The Straits Times, ABC, the Australian
Antarctic Program and Copernicus.

## How it is made

`main.py` draws the whole page from scratch with the Python 3.13 standard
library only (no network, no files read): a hand-built 5x7 bitmap font, a
small raster canvas, and a from-scratch PNG encoder. Running it twice
produces byte-identical output.

```sh
python3 main.py            # writes entry.png next to main.py
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

The program writes to `MAKEFUN_OUTPUT_DIR` when set, otherwise to `/output`
when it exists, otherwise beside the script.

## Entry

- Competition: `news-image-20261127` — "Sum up 2026-11-27's world news in
  one image" ([make.fun](https://make.fun/c/news-image-20261127))
- Image: `entry.png`, 1024x1024, under 1 MiB
- License: MIT (see `LICENSE`)
