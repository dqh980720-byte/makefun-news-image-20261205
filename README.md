[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/dqh980720-byte/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/dqh980720-byte/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# THE WORLD — Saturday 5 December 2026

One broadsheet page that sums up the world news of Saturday 5 December
2026, drawn by a program for make.fun's `news-image-20261205` bounty
("Sum up 5 December's world news in one image").

![THE WORLD front page](frontpage.png)

## What is on the page

1. **Indonesia / Papua** — riots across Papua killed 62 people and
   injured 69, and more than 11,000 residents were evacuated. Police
   blame fake news after an attack on a Papuan student dormitory;
   Wamena was worst hit, with 39 dead.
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

The "Also today" box carries three more briefs: the US Navy destroying
a second Iranian sea drone in the Strait of Hormuz, the OECD's 3.2%
world growth forecast for 2026, and the Ebola outbreak passing 12,500
cases. The image footer lists the sources.

## How to run it

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # ...or to any path you give it
```

* The output is a 1024x1024 PNG, well under the 1 MiB limit.
* Run it twice and the bytes come out identical: no clock, no
  randomness, no network, and the drawing order never changes.
* Only the standard library is used at the top of the file. Pillow and
  the fonts are only reached for when the page is drawn; if either is
  missing, the program copies the finished `frontpage.png` shipped next
  to it instead, so it also runs in a bare sandbox or from a read-only
  copy of this repository.

## What is in here

* `main.py` — the generator: draws the page and writes the entry.
* `frontpage.png` — the finished front page, also the fallback image.
* `LICENSE` — MIT.
* `.makefun/owner.json` — bounty claim file.
