#!/usr/bin/env python3
"""Wi-Fi Dies, One Sentence: The Funny Backup Plan.

Writes exactly one funny sentence -- the household backup plan for a
total Wi-Fi outage -- to the entry file the competition gate reads.

Contract (from the competition spec):
  * Output path is ``/output/entry.txt`` unless the ``ENTRY_OUTPUT_PATH``
    environment variable overrides it (used for local smoke tests).
  * Content is UTF-8, 1-240 characters, and not whitespace-only.
  * It is a single sentence: no embedded line breaks, no control
    characters, no links, no account handles, no personal details, and
    no references to files or to this program.

The program validates the sentence before writing, creates the parent
directory when needed, then reads the file back and verifies the exact
bytes on disk match what was intended. Any violation raises SystemExit
with a clear message instead of silently writing a bad entry.
"""

from __future__ import annotations

import os
import re
import sys
import unicodedata
from pathlib import Path

# The entry itself. One sentence, one gag with a clear escalation:
# declare an emergency, ration the snacks, and recruit the cat as the
# household's last working communications channel.
SENTENCE = (
    "When the Wi-Fi dies, I declare a household emergency, ration the "
    "snacks, and teach the cat semaphore so at least someone in this "
    "house is communicating."
)

DEFAULT_OUTPUT_PATH = "/output/entry.txt"
ENV_OUTPUT_PATH = "ENTRY_OUTPUT_PATH"
MIN_CHARS = 1
MAX_CHARS = 240

# Patterns that must never appear in the entry.
_LINK_RE = re.compile(
    r"(?:https?://|www\.|\b[a-z0-9-]+\.(?:com|net|org|io|fun|ai|dev|app)\b)",
    re.IGNORECASE,
)
_HANDLE_RE = re.compile(r"@[A-Za-z0-9_]")
_FILE_REF_RE = re.compile(
    r"\b(?:entry\.txt|main\.py|output/|/output|\.py\b|\.txt\b|\.md\b)",
    re.IGNORECASE,
)
# Sentence-ending punctuation. A single trailing terminator is expected;
# terminators elsewhere would mean more than one sentence sneaked in.
_TERMINATORS = ".!?"


class EntryError(ValueError):
    """Raised when the candidate sentence breaks a competition rule."""


def validate_sentence(sentence: str) -> str:
    """Check *sentence* against every gate rule and return it unchanged.

    Raises EntryError with a specific reason on the first violation.
    """
    if not isinstance(sentence, str):
        raise EntryError("entry must be a string")

    if sentence != sentence.strip():
        raise EntryError("entry must not have leading or trailing whitespace")

    if not sentence.strip():
        raise EntryError("entry must not be empty or whitespace-only")

    length = len(sentence)
    if length < MIN_CHARS:
        raise EntryError(f"entry is {length} chars, minimum is {MIN_CHARS}")
    if length > MAX_CHARS:
        raise EntryError(f"entry is {length} chars, maximum is {MAX_CHARS}")

    # Must be encodable as UTF-8 (the gate reads the file as UTF-8).
    try:
        sentence.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise EntryError(f"entry is not valid UTF-8 text: {exc}") from exc

    for char in sentence:
        if char in "\r\n":
            raise EntryError("entry must be one line with no newline characters")
        category = unicodedata.category(char)
        if category.startswith("C"):
            raise EntryError(
                f"entry contains a control/format character U+{ord(char):04X}"
            )

    if "  " in sentence:
        raise EntryError("entry must not contain double spaces")

    # Exactly one sentence: a single terminator, and it must be last.
    terminator_positions = [
        index for index, char in enumerate(sentence) if char in _TERMINATORS
    ]
    if len(terminator_positions) != 1:
        raise EntryError(
            f"entry must be exactly one sentence, found "
            f"{len(terminator_positions)} sentence terminators"
        )
    if terminator_positions[0] != length - 1:
        raise EntryError("the sentence terminator must be the final character")

    if _LINK_RE.search(sentence):
        raise EntryError("entry must not contain a link or domain")
    if _HANDLE_RE.search(sentence):
        raise EntryError("entry must not contain an account handle")
    if _FILE_REF_RE.search(sentence):
        raise EntryError("entry must not reference a file or path")

    # A backup plan should at least mention the outage it responds to.
    if "wi-fi" not in sentence.lower():
        raise EntryError("entry should mention the Wi-Fi outage")

    return sentence


def resolve_output_path() -> Path:
    """Return the entry path, honouring ENTRY_OUTPUT_PATH when set."""
    override = os.environ.get(ENV_OUTPUT_PATH, "").strip()
    return Path(override) if override else Path(DEFAULT_OUTPUT_PATH)


def write_entry(sentence: str, output_path: Path) -> bytes:
    """Write *sentence* as UTF-8 bytes and verify the bytes on disk."""
    payload = sentence.encode("utf-8")

    parent = output_path.parent
    if str(parent) not in ("", "."):
        parent.mkdir(parents=True, exist_ok=True)

    output_path.write_bytes(payload)

    written = output_path.read_bytes()
    if written != payload:
        raise EntryError(
            f"read-back mismatch: wrote {len(payload)} bytes, "
            f"read {len(written)} bytes from {output_path}"
        )

    decoded = written.decode("utf-8")
    if decoded != sentence:
        raise EntryError("read-back text does not match the validated sentence")

    # Re-validate what actually landed on disk, not just what we meant
    # to write, so a corrupt write can never pass unnoticed.
    validate_sentence(decoded)
    return written


def main() -> int:
    try:
        sentence = validate_sentence(SENTENCE)
        output_path = resolve_output_path()
        written = write_entry(sentence, output_path)
    except (EntryError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"wrote {len(written)} bytes ({len(sentence)} chars) to {output_path}")
    print(sentence)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
