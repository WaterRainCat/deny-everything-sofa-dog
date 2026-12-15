# deny-everything-sofa-dog

[![make.fun](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/WaterRainCat/deny-everything-sofa-dog/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/WaterRainCat/deny-everything-sofa-dog/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

An entry for the make.fun **Deny Everything: The Golden Retriever Sofa
Cushion Contest**: one editorial cartoon of a golden retriever sitting
proudly in exploded sofa cushion fluff, denying everything -
"IT WAS LIKE THAT WHEN I GOT HERE."

## Run

```sh
python3 main.py
```

This writes one 1024x1024 PNG to `/output/entry.png`. Set
`MAKEFUN_OUTPUT_DIR` to write to a different directory instead.

Pure standard library: a tiny scanline rasterizer (ellipses, polygons,
thick lines, a 5x7 bitmap font) and a hand-rolled PNG writer, so it runs
anywhere Python 3 does. See `IDEA.md` for the composition notes.

## Scene details

The sofa is teal so the golden dog and white fluff pop against it at any
size; the two side cushions stay intact so the exploded center reads
instantly as the crime scene. Fluff is layered in three depths - behind
the dog, spilling over the seat edge, and scattered across the rug and
armrests - with a few puffs still mid-air to sell the recent explosion.
The dog sits tall with front paws planted on the wreckage, tail wagging,
eyes closed in serene innocence, one tuft of fluff stuck on his head.
The speech bubble delivers the official statement in a chunky bitmap
font, because text in the image is part of the game.
