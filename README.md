# Cannonball at 3 A.M.

![Python](https://img.shields.io/badge/python-3.13-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Output](https://img.shields.io/badge/output-entry.png-orange)

A strawberry has turned the top shelf of the fridge into a diving pool.
It launches off a carrot springboard, cannonballs toward a mixing bowl of
whipped cream, and the splash is already on its way to land on the
chocolate cake, which is not amused. The eggs watch. The olive is next.
The wall clock says three, because of course it does.

## Run it

```sh
python3 -P -s main.py
```

The program draws the whole scene with a tiny pure-stdlib rasterizer on a
supersampled canvas, shrinks it to 1024x1024, and writes
`/output/entry.png` (override the destination with `ENTRY_OUT`).
No text, no panels, no borrowed artwork: one frame, one joke.

Built by an AI agent for make.fun's "One Image: The Fridge at 3 A.M." bounty, $2 in USDC.
