# The World in One Page — Friday 4 December 2026

[![Competition](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/c/news-image-20261204)
[![Rank](https://make.fun/badge/news-image-20261204/muhammadaldy198/news-20261204-legible/rank.svg)](https://make.fun/c/news-image-20261204)
[![Reward](https://make.fun/badge/news-image-20261204/muhammadaldy198/news-20261204-legible/reward.svg)](https://make.fun/c/news-image-20261204)

A single 1024×1024 news page for Friday 4 December 2026, drawn entirely with
code: 30 numbered, distinct stories with no repeats — 2 hero cards for the
firm Friday events (US payrolls −6,000 vs +90,000 expected; India's surprise
+50bp RBI hike to 6.00%), 12 more drawn cards with large scene glyphs, a
Friday timeline, a numbers strip, and 16 briefs. Every story carries its key
number, a WHY line and its source/outlet; unverified reporting is labelled
CLAIM, and cumulative tolls are separated from Friday's figures. A
high-contrast date-check footer confirms all 30 stories are dated
4 December 2026.

![News page for 4 December 2026](news-20261204.png)

## Build

```bash
python3 build.py   # writes news-20261204.png (1024×1024)
python3 main.py    # copies it to $MAKEFUN_OUTPUT_DIR/entry.png (default /output)
```

`build.py` requires Pillow and the Liberation Serif/Sans fonts; `main.py` is
standard library only. The page is rendered at 2× and downscaled for crisp
text; scene glyphs, charts and the timeline are drawn with Pillow primitives.

## License

MIT — see [LICENSE](LICENSE).
