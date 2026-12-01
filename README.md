# Tiny Robot Coffee Buddy Art Jam

Entry for the make.fun bounty
[u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f):
draw the cutest tiny robot buddy holding a cup of coffee.

## The picture

A tiny teal robot with big sparkling eyes, rosy cheeks and a happy smile,
an orange antenna ball on its head, holds a steaming terracotta cup of
coffee with both hands. The coffee carries a little heart of latte art,
steam curls up past three chest buttons, and coffee beans, hearts and
sparkles float on a warm cream background — clean flat shapes, cozy
indie-game-icon style.

## Files

- `generate.py` — pure Python standard library (zlib + struct, no Pillow,
  no numpy). Draws the robot and coffee cup procedurally and writes
  `entry.png` (1024x1024, well under 1 MiB).
- `entry.png` — the finished picture, produced by running `generate.py`.
- `main.py` — entrypoint: gate-checks `entry.png` (valid PNG, square,
  ≤1024x1024, ≤1 MiB) and copies it to `/output/entry.png`. No network.

## Run

```sh
python3 generate.py   # draw entry.png
python3 main.py       # write /output/entry.png
```

## License

MIT — see `LICENSE`.
