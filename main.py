"""Fastest run-length decoder.

Input: one line of pairs (lowercase letter + decimal count), LF-terminated,
in the only file under /input. Output: each letter repeated its count of
times, plus one LF, to the matching file under /output.

Method (no regex, no per-pair count parsing for common counts):
- letters: bytes.translate deleting digits and the LF (one C scan);
- counts: translate letters/LF to spaces on d[1:] (skipping the first
  letter so the first count is not preceded by a space), then split(b" ")
  -- the trailing empty piece after the final space is ignored by zip;
- runs for counts 1..32 are prebuilt once as tuples indexed directly by
  the letter byte, so the hot loop is a dict lookup + tuple index +
  list append, with a KeyError fallback that parses larger counts.
  Small inputs skip the cache build entirely.
- one b"".join and one write.
"""

from itertools import repeat
from os import environ, listdir

LETTERS = (
    b"a", b"b", b"c", b"d", b"e", b"f", b"g", b"h", b"i", b"j", b"k", b"l",
    b"m", b"n", b"o", b"p", b"q", b"r", b"s", b"t", b"u", b"v", b"w", b"x",
    b"y", b"z",
)
# Letter byte -> single-letter bytes, indexed by the byte value itself.
SINGLE = (b"",) * 97 + LETTERS
# Letters and LF become spaces, leaving the counts separated by spaces.
TO_SPACE = bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz\n", b" " * 27)


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as f:
        d = f.read()
    letters = d.translate(None, b"0123456789\n")
    counts = d[1:].translate(TO_SPACE).split(b" ")
    parts = []
    append = parts.append
    if len(d) > 8192:
        # count bytes -> tuple of prebuilt runs, indexed by letter byte.
        runs = {
            b"%d" % c: (b"",) * 97 + tuple(map(bytes.__mul__, LETTERS, repeat(c, 26)))
            for c in range(1, 33)
        }
        single = SINGLE
        for letter, count in zip(letters, counts):
            try:
                append(runs[count][letter])
            except KeyError:
                append(single[letter] * int(count))
    else:
        single = SINGLE
        for letter, count in zip(letters, counts):
            append(single[letter] * int(count))
    append(b"\n")
    with open(out_dir + "/" + name[:-2] + "out", "wb") as f:
        f.write(b"".join(parts))


main()
