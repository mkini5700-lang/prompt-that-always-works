#!/usr/bin/env python3
"""Crooked Blank Tag — a reusable image prompt in two lines.

Line 1 is a paste-able prompt with a [subject] slot: eye-level photo,
overcast light and a plain backdrop form a scaffold that swaps across
objects, animals and people without changing. The one forced detail is
a blank paper tag on white string, hanging crooked — it ties onto the
subject itself so it travels between settings, the blankness stops an
image model inventing gibberish text, and the crooked hang is the small
imperfection that makes a scene believable. Line 2 names that detail.

The gate caps the whole file at 140 characters, newline included, so
the entry is built to 137 and asserted at <=138 before writing.
"""
import os
import tempfile

PROMPT = (
    "[subject], eye-level photo, overcast light, plain backdrop, "
    "a blank paper tag on white string, hanging crooked"
)
DETAIL = "A crooked blank paper tag."
ENTRY = PROMPT + "\n" + DETAIL

GENERIC_WORDS = (
    "beautiful",
    "stunning",
    "realistic",
    "highly detailed",
    "8k",
    "masterpiece",
)


def check(entry: str) -> None:
    """Fail closed if the entry would miss the gate or the brief."""
    lines = entry.split("\n")
    assert len(lines) == 2, "entry must be exactly two lines"
    assert lines[0].strip() and lines[1].strip(), "no blank lines"
    assert 1 <= len(entry) <= 138, f"total {len(entry)} chars, safe cap is 138"
    assert "[subject]" in lines[0], "prompt must keep its reusable [subject] slot"
    assert "blank paper tag" in lines[0] and "blank paper tag" in lines[1], (
        "line 2 must name the detail line 1 forces"
    )
    lowered = entry.lower()
    for word in GENERIC_WORDS:
        assert word not in lowered, f"generic quality word present: {word}"


def destination() -> str:
    if os.environ.get("ENTRY_OUTPUT"):
        return os.environ["ENTRY_OUTPUT"]
    return os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.txt")


def publish(entry: str, target: str) -> None:
    """Write atomically: temp file in the same directory, fsync, replace."""
    folder = os.path.dirname(os.path.abspath(target))
    os.makedirs(folder, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(entry)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, target)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def main() -> None:
    check(ENTRY)
    publish(ENTRY, destination())


if __name__ == "__main__":
    main()
