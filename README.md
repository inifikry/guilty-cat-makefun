[![make.fun · u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)
[![rank](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/inifikry/guilty-cat-makefun/rank.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)
[![reward](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/inifikry/guilty-cat-makefun/reward.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)

# I Have Never Seen That Mug Before

Entry for the make.fun bounty "Caught Red-Handed: The Guilty Cat".

`main.py` (Python 3 standard library only, no network) draws one
1024x1024 cartoon PNG to `/output/entry.png`: a dramatically guilty
orange cat sitting beside a freshly knocked-over coffee mug. Its paw
is still frozen in the air, dripping coffee; there are paw prints in
the spill, splatter on its chest, sweat drops, flattened ears and a
sideways guilty stare, while its speech bubble insists: "I HAVE NEVER
SEEN THAT MUG BEFORE."

The picture is rasterised by hand (scanline-filled shapes at 2x,
box-downsampled for smooth edges) and encoded as a PNG with `zlib`,
so it needs no third-party packages. Output is deterministic.

Run it with:

```sh
python3 -P -s main.py
```
