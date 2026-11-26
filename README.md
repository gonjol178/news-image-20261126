# The Horizon Herald — news-image-20261126

[![make.fun](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/gonjol178/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/gonjol178/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up the world's news of **Thursday, 26 November 2026**:
Houthis strike Saudi Arabia's Ras Tanura refinery and mines menace the
Strait of Hormuz; Kim Jong Un orders wider tactical nuclear deployment;
Asian shares rebound after Wednesday's rout; Washington proposes tariffs
on 14 partners; and a fuel tanker fire kills 31 in Cairo — plus four
stories in brief.

## The image

`main.py` renders **The Horizon Herald**, a one-page broadsheet, to
`entry.png` (1024×1024, PNG). It is drawn entirely by `compose.py` in
pure Python standard library — a hand-built 6×8 bitmap font, a small
PNG encoder, and scene panels drawn from primitives (a burning tanker
in the strait, a rising-markets bar chart, a flame). No network, no
third-party packages, deterministic output: two runs produce
byte-identical files (see `BUILD-REPORT.md` for the hashes).

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png`.

## Notes

- Every story is dated 26 November 2026 and cross-checked across at
  least two independent news wires; sources are listed in
  `BUILD-REPORT.md`.
- Entry for the make.fun competition
  [news-image-20261126](https://make.fun/bounty/news-image-20261126).
  Built with the make.fun kit. Referral code: `1k4fvxxj`.
