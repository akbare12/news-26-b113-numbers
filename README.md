[![news-26-b113-numbers](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b113-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b113-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

# The World in One Day — Thursday 26 November 2026

One image summing up the world's news of Thursday 26 November 2026:
50 stories across 10 regions, every story verified against reporting
of that day (Reuters, AP, BBC, CNN, NPR, UKMTO, ONS, FCC, KCNA,
Al Jazeera).

## The three biggest stories

1. **Macy's 100th Thanksgiving Parade postponed** — the first time
   ever for weather. A nor'easter brought a high wind warning from
   10:00 and gusts to 60 mph; the parade moves to Sat 28 Nov,
   08:30 ET.
2. **Hormuz: IRGC claims 2 tankers hit by mines** — a supertanker
   carrying over 2 million barrels. The claim is unverified; UKMTO
   confirms a blast near a tanker west of Dubai. Brent $93.8.
3. **Trump tariffs: global markets rebound** — STOXX 600 +1.6%,
   MSCI +0.4% as the salvo on 14 partners (China 20%, EU 15%) is
   judged less harsh than feared.

## How the image is built

Layout V109: masthead → DATE CHECK → 10 cards (5×2) → hero 1
full-width → heroes 2+3 side by side → ALSO (3 columns, 37 more
stories) → world map with 11 pinned locations + a six-moment
timeline → sources footer.

- `[C]` confirmed, `[R]` reported, `[CL]` claim — every card and
  every ALSO item carries its tag.
- **DATE CHECK** lists the seven stories deliberately left out
  because they are not 26 Nov news: COP31 failed 22 Nov,
  Shenzhou-24 25 Nov, Cairo tanker (31 dead) 25 Nov, Cartagena
  hostages 25 Nov, Australia–Solomon pact 25 Nov, UK energy +26%
  25 Nov, Huawei convicted 24 Nov.
- 25 Nov items inside the image are marked `[CL]` with the date
  shown (SpaceX FCC approval, Andy Taylor's death announced).

## Files

- `gen.py` — renders `entry.png` with PIL (build time only). It
  asserts its own layout: every text box inside its frame, every
  deck wrapped with no word lost, headlines clear of the art, every
  map dot on land (point-in-polygon), dot labels ≥ 9 px with ≥ 18 px
  between dots, leader lines clear of other labels, and the first
  and last timeline items fully inside the canvas. Deterministic:
  two runs produce byte-identical output.
- `main.py` — standard library only; copies `entry.png` to
  `MAKEFUN_OUTPUT_DIR` and verifies the copy byte for byte.
- `entry.png` — the submitted image, 1024×1024, under 1 MiB.

## Verification

- `gen.py` run twice: byte-identical output, sha256
  `c2cc42c11a53974eddd890999d0ad3d207ad8727c6fc00c840ee6d9f1e7a7ebd`,
  186,661 bytes, 1024×1024.
- Stdlib-venv simulation (fresh venv without Pillow, different cwd,
  empty output dir, read-only repo copy): `import PIL` fails as
  expected, `main.py` exits 0, output sha matches `entry.png` sha.

## License

MIT — see `LICENSE`.
