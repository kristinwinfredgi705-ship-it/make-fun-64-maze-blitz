"""64-Maze Blitz: exact shortest paths for a batch of grid mazes.

Reads the single input file in ``/input`` (``/input/<id>.in``) and
writes one answer per maze to ``/output/<id>.out``: the minimum number
of 4-directional steps from ``S`` to ``E``, or ``-1`` when ``E`` is
unreachable.  Input is ``T`` (1..64), then per maze ``R C``
(2 <= R, C <= 120) followed by ``R`` rows of ``C`` characters
(``#`` wall, ``.`` open, ``S`` start, ``E`` exit, exactly one of
each); numbers are decimal separated by one space, every line ends
with LF, and there are no blank lines.  At most 250,000 cells per
test.  The parser relies on that exact layout to slice each maze's
rows straight out of the input bytes without building a token list.

Algorithm: each maze is packed into one Python integer used as a
bitmask of its open cells, and a bidirectional breadth-first search
expands one whole layer at a time with a handful of big-integer
shifts executed in C.  Pure Python 3.13 standard library, no network,
fully deterministic: the same input always writes the same output.
"""

import os

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"
INPUT_SUFFIX = ".in"
OUTPUT_SUFFIX = ".out"

# Maze characters as binary digits for int(..., 2): '#' and the LF at
# the end of each row -> '0' (wall), every open cell ('.', 'S', 'E')
# -> '1'.  The translated LF is the guard bit between rows.
_OPEN_DIGITS = bytes.maketrans(b"#.SE\n", b"01110")
_START = b"S"
_EXIT = b"E"
_NEWLINE = b"\n"
_SPACE = b" "
_UNREACHABLE = -1


def solve_one(block, c_count):
    """Exact shortest path (4-directional) via bidirectional bitset BFS.

    ``block`` is the maze's ``R`` rows exactly as they appear in the
    input, LF after each row.  Translating the block to binary
    digits and parsing it as one integer packs the maze in two C
    calls instead of a Python loop over its rows.  The LF guard bit
    at the end of each row is the only border needed: a horizontal
    step off either end of a row lands on a guard bit (or past the
    end of the integer), never on a cell of the neighbouring row,
    while a vertical step shifts by the row stride ``c_count + 1``.
    Within the block the first character is the most significant
    bit, so columns are mirrored; mirroring preserves adjacency,
    hence distances, as long as the start and exit bits use the
    same layout -- they do, being located by their offsets in the
    same block.

    ``front_a``/``front_b`` are the cells at the current distance
    from ``S``/``E``, ``seen_a``/``seen_b`` everything reached so
    far, and ``rest_a``/``rest_b`` the open cells not yet reached
    from that side, so a new layer is the four shifts of the
    frontier masked by ``rest``.  Layers alternate between the two
    ends; ``dist`` counts the layers expanded from both ends, which
    is exactly ``dist_from_S + dist_from_E`` for the layer being
    added, so the first layer that touches the other side's seen
    set completes a shortest path of length ``dist``.  Searching
    from both ends also ends unreachable cases quickly when ``S``
    or ``E`` sits in a small walled pocket: that side's frontier
    empties after a few layers, whatever the rest of the maze holds.
    Peak extra memory per maze is the block slice and its
    translation (both freed with the next maze) plus six bitmasks
    of about ``R * (C + 1) / 8`` bytes each.
    """
    open_mask = int(block.translate(_OPEN_DIGITS), 2)
    last_bit = len(block) - 1
    start = 1 << (last_bit - block.find(_START))
    target = 1 << (last_bit - block.find(_EXIT))
    front_a = start
    front_b = target
    seen_a = start
    seen_b = target
    rest_a = open_mask ^ start
    rest_b = open_mask ^ target
    del open_mask, block
    width = c_count + 1
    dist = 0
    while True:
        # Expand the S side by one layer.
        front_a = (
            (front_a << 1) | (front_a >> 1)
            | (front_a << width) | (front_a >> width)
        ) & rest_a
        dist += 1
        if front_a & seen_b:
            return dist
        if not front_a:
            return _UNREACHABLE
        seen_a |= front_a
        rest_a ^= front_a
        # Expand the E side by one layer.
        front_b = (
            (front_b << 1) | (front_b >> 1)
            | (front_b << width) | (front_b >> width)
        ) & rest_b
        dist += 1
        if front_b & seen_a:
            return dist
        if not front_b:
            return _UNREACHABLE
        seen_b |= front_b
        rest_b ^= front_b


def main():
    """Solve the batch in the only file in /input, write /output."""
    name = os.listdir(INPUT_DIR)[0]
    with open(INPUT_DIR + "/" + name, "rb") as fh:
        data = fh.read()
    # First line is T; each maze is an "R C" line then R rows of
    # C characters plus LF, so its block is R * (C + 1) bytes.
    newline = data.find(_NEWLINE)
    total = int(data[:newline])
    pos = newline + 1
    answers = []
    for _ in range(total):
        newline = data.find(_NEWLINE, pos)
        space = data.find(_SPACE, pos)
        r_count = int(data[pos:space])
        c_count = int(data[space + 1:newline])
        begin = newline + 1
        end = begin + r_count * (c_count + 1)
        answers.append(str(solve_one(data[begin:end], c_count)))
        pos = end
    if name.endswith(INPUT_SUFFIX):
        out_name = name[:-len(INPUT_SUFFIX)] + OUTPUT_SUFFIX
    else:
        out_name = name + OUTPUT_SUFFIX
    with open(OUTPUT_DIR + "/" + out_name, "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
