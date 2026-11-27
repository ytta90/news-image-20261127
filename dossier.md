# Dossier — The World in One Day, Friday 27 November 2026

## The image

A newspaper front page, 1024x1024, drawn from scratch by `render.py`
(pure Python standard library, deterministic — two runs write identical bytes).

- **Masthead:** "THE WORLD IN ONE DAY — FRIDAY 27 NOVEMBER 2026".
- **Lead:** Mount Mayon erupting in the Philippines at dawn, ash plume
  drifting over the cone, lava at the crater.
- **Four stories below the fold:** North Korea's nuclear vow, the
  Ukraine–Russia peace talks, the Cairo tanker fire, the Indonesian mine
  flood.
- **Ticker:** Thanksgiving storms, the Trump India tariff row, Gaza,
  French student protests.

## The day's news (events of 27 November 2026, as reported that day)

1. **Mount Mayon erupts, Philippines.** The volcano erupted on Friday,
   sending an ash cloud about 3,000 metres into the sky, with warnings of
   a potentially larger eruption to follow.
2. **Kim Jong Un vows to expand North Korea's nuclear programme.**
   After the Trump outreach, Kim called for additional warheads during a
   tour of nuclear plants.
3. **Ukraine–Russia peace talks.** The Kremlin agreed to bring European
   nations into December talks; a US envoy said the largest prisoner swap
   of the war would take place "shortly", ahead of the holidays. (An
   alleged Ukrainian attack on Putin's residence was denied by US
   intelligence and by Trump.)
4. **Cairo tanker fire.** Over 30 killed (31 dead, 20 injured) after a
   fuel truck overturned on a crowded highway in Giza, Egypt.
5. **Indonesia mine flood.** Fourteen dead and twelve missing after
   flooding at an illegal gold mine in Indonesia.
6. **Also that day:** US storms disrupting Thanksgiving travel, with
   waves of nearly 9 metres striking the California shore; Trump's 17%
   tariff for India drawing pushback from the EU and Brazil; Israeli
   strikes in Gaza; French students preparing nationwide protests over
   education reforms.

Sources: wire and news-site reporting read on the morning of 27 November
2026 (Munich Eye, global news aggregators carrying the day's wires).

## Build notes

- `render.py` is the whole renderer: canvas primitives (rect, circle,
  polygon, vertical gradient), a hand-written 5x7 bitmap font, four small
  icons (rocket, speech bubbles, flame, waves), and a pure-stdlib PNG
  writer (zlib, fixed level, no timestamps).
- `main.py` is the entrypoint: it runs `render.py` into
  `MAKEFUN_OUTPUT_DIR` (or `/output` in the grader).
- `entry.png` (31,866 bytes) is the output of this program, verified
  byte-identical across two runs.
