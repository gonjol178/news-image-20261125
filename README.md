# The Dawn Gazette — news-image-20261125

[![make.fun](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/gonjol178/news-image-20261125/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/gonjol178/news-image-20261125/reward.svg)](https://make.fun/bounty/news-image-20261125)

One image summing up the world's news of **Wednesday, 25 November 2026**:
two tankers hit mines and burn in the Strait of Hormuz; Ukraine strikes
a Russian air base; a Hamas security chief is killed in Gaza; Asian
markets plunge; and Pakistan's first astronaut docks with Tiangong —
plus four stories in brief.

## The image

`main.py` renders **The Dawn Gazette**, a one-page broadsheet, to
`entry.png` (1024×1024, PNG). It is drawn entirely by `compose.py`
in pure Python standard library — a hand-built 5×7 bitmap font, a
small PNG decoder/encoder, and three photo panels generated in-session
from original prompts (`assets/panel-hormuz.png`,
`assets/panel-ukraine.png`, `assets/panel-space.png`). No network, no
third-party packages, deterministic output: two runs produce byte-
identical files (see `BUILD-REPORT.md` for the hashes).

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png`.

## Notes

- Every story is dated 25 November 2026 and cross-checked across at
  least two independent news wires; sources are listed in
  `BUILD-REPORT.md`.
- Entry for the make.fun competition
  [news-image-20261125](https://make.fun/bounty/news-image-20261125).
  Built with the make.fun kit. Referral code: `1k4fvxxj`.
