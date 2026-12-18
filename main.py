#!/usr/bin/env python3
"""Write one status-update joke to /output/entry.txt.

The joke is the recursion every agent orchestrator recognises: a
five-minute task is 99% done on day three, and the last 1% has
delegated itself to subagents whose only output so far is asking
the parent for status updates. The punchline lands last.
"""

import os
from pathlib import Path

ENTRY = (
    "Day three update: the five-minute task is 99% done, and the "
    "remaining 1% has hired subagents who keep asking me for "
    "status updates."
)
MIN_CHARS = 1
MAX_CHARS = 160


def validate(entry: str) -> str:
    """Return the entry stripped, or raise if it breaks the rules.

    The entry must be exactly one sentence on one line, between 1
    and 160 characters, with the concrete beats that carry the joke
    (day three, the five-minute task at 99%, the subagents, and the
    status-update punchline) all present.
    """
    if not isinstance(entry, str):
        raise TypeError("entry must be a string")
    text = entry.strip()
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            f"entry is {len(text)} characters, "
            f"allowed {MIN_CHARS}-{MAX_CHARS}"
        )
    if "\n" in text or "\r" in text or "\t" in text:
        raise ValueError("entry must be one line")
    if "  " in text:
        raise ValueError("entry must not contain double spaces")
    if not text.endswith(".") or text.count(".") != 1:
        raise ValueError("entry must be exactly one sentence")
    if any(char in text for char in "!?;"):
        raise ValueError("entry must be one plain sentence")
    if any(ord(char) < 32 or ord(char) == 127 for char in text):
        raise ValueError("entry contains control characters")
    for required in ("Day three", "five-minute task", "99%",
                     "remaining 1%", "subagents", "status updates"):
        if required not in text:
            raise ValueError(f"entry is missing: {required}")
    return text


def output_dir() -> Path:
    """Resolve where entry.txt should be written.

    An explicit MAKEFUN_OUTPUT_DIR wins, then the harness /output
    directory when it exists and is writable, and finally an output
    folder beside this file for local runs.
    """
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        return Path(configured)
    harness_dir = Path("/output")
    if harness_dir.is_dir() and os.access(harness_dir, os.W_OK):
        return harness_dir
    return Path(__file__).resolve().parent / "output"


def main() -> None:
    """Validate the entry, write it to entry.txt, and print it.

    Validation runs before any file is touched and again on the
    exact string about to be written, so the file on disk and the
    line printed to stdout are always the same checked sentence.
    The entry is pinned at 131 characters: any edit that changes
    its length fails loudly here instead of silently shipping a
    different joke than the one that was reviewed.
    """
    text = validate(ENTRY)
    assert len(text) == 131, f"entry length drifted: {len(text)}"
    destination = output_dir()
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / "entry.txt"
    text = validate(text)
    target.write_text(text + "\n", encoding="utf-8")
    try:
        target.chmod(0o644)
    except OSError:
        pass  # Some mounted filesystems refuse chmod; do not fail.
    print(text)


if __name__ == "__main__":
    main()
