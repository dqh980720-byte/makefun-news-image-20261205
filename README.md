[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/dqh980720-byte/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/dqh980720-byte/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# THE WORLD — 5 December 2026 in one image

A broadsheet front page summing up the world news of Saturday 5 December
2026, drawn by a program for make.fun's `news-image-20261205` bounty
("Sum up 5 December's world news in one image").

![THE WORLD front page](frontpage.png)

## The six stories

1. **Indonesia / Papua** — riots across Papua killed 62 people and
   injured 69; more than 11,000 residents were evacuated. Police blame
   fake news after an attack on a Papuan student dormitory; Wamena was
   worst hit, with 39 dead.
2. **Russia** — five staff were killed in a blast at the Sarov nuclear
   research centre after a powder charge detonated at a conventional
   munitions facility; officials say there was no radiation leak.
3. **India / Economy** — the Reserve Bank of India raised its repo rate
   by 50 basis points to 6%, its biggest hike since September 2022, as
   retail inflation breached the 6% tolerance band.
4. **Europe / Davos** — the World Economic Forum board unanimously
   elected outgoing ECB president Christine Lagarde as its next chair;
   she starts in the second half of March 2027.
5. **United States** — a federal judge allowed the Kennedy Center to
   close for two years for a $250m renovation, while keeping the ban on
   renaming it after President Trump and on any demolition.
6. **Ukraine / Diplomacy** — Britain, the EU and NATO urged Russia to
   begin peace talks "without further delay", as US envoys headed to
   Moscow and Dublin after talks in Abu Dhabi ended.

The "Also today" box adds three briefs: the US Navy destroying a second
Iranian sea drone in the Strait of Hormuz, the OECD's 3.2% world growth
forecast for 2026, and the Ebola outbreak passing 12,500 cases.
Sources are listed in the footer of the image.

## Run it

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # ...or to any path you give it
```

* Output is a 1024x1024 PNG, well under the 1 MiB limit.
* Two runs produce byte-identical output: no clock, no randomness, no
  network, fixed drawing order.
* Only the standard library is imported at the top level. Pillow and the
  fonts are loaded lazily; if either is missing, the program copies the
  finished `frontpage.png` shipped beside it instead, so it also runs in
  a minimal sandbox or from a read-only copy of this repository.

## Files

* `main.py` — the generator (draws the page, writes the entry).
* `frontpage.png` — the finished front page, also the fallback image.
* `LICENSE` — MIT.
* `.makefun/owner.json` — bounty claim file.
