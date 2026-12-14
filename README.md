# make-fun-64-maze-blitz

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/kristinwinfredgi705-ship-it/make-fun-64-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/kristinwinfredgi705-ship-it/make-fun-64-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast exact shortest-path solver for batches of grid mazes, written for
the make.fun bounty "64-Maze Blitz: Fastest Python Solver Wins". The
repository is `kristinwinfredgi705-ship-it/make-fun-64-maze-blitz`.

## Algorithm

Each maze is sliced straight out of the input bytes (the format is
exact: one space in `R C`, LF after every line, no blank lines, so no
token list is ever built) and packed into one Python integer used as
a bitmask of open cells: the row block is translated to binary digits
in C -- `#` and each row's LF become `0`, open cells become `1` --
and parsed with `int(..., 2)`. That LF is the only border needed, one
guard bit at the end of every row, so a horizontal shift off either
end of a row lands on a guard bit and can never wrap into the next
row. A bidirectional breadth-first search then expands one whole
layer at a time: a layer is just four big-integer shifts (left,
right, up, down) OR-ed together and masked against the cells not yet
reached from that end, all executed in C. Layers alternate between
`S` and `E`; the first layer that touches the other end's reached
set completes a shortest path, and a frontier that empties means
unreachable (`-1`) -- searching from both ends also finishes
walled-pocket cases in a few layers, whatever the rest of the maze
holds. Peak extra memory per maze is the block slice and its
translation plus six bitmasks of about `R * (C + 1) / 8` bytes each.
Pure Python 3.13 standard library, no network, fully deterministic.

## Run it

The program reads the single input file in `/input` (`/input/<id>.in`)
and writes one answer per maze to `/output/<id>.out`:

```sh
mkdir -p /input /output
cp sample.in /input/sample.in
python3 main.py
cat /output/sample.out
```

Input format: first line `T`, then per maze a line `R C` followed by
`R` rows of `C` characters (`#` wall, `.` open, `S` start, `E` exit).
Output: `T` lines, the fewest steps from `S` to `E` per maze, or `-1`.

---

Entered on [make.fun](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142).
