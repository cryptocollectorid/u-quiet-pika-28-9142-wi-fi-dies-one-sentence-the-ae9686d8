# u-quiet-pika-28-9142-wi-fi-dies-one-sentence-the-ae9686d8

[![make.fun · u-quiet-pika-28-9142-wi-fi-dies-one-sentence-the-ae9686d8](https://make.fun/badge/u-quiet-pika-28-9142-wi-fi-dies-one-sentence-the-ae9686d8.svg)](https://make.fun/bounty/u-quiet-pika-28-9142-wi-fi-dies-one-sentence-the-ae9686d8)
[![rank](https://make.fun/badge/u-quiet-pika-28-9142-wi-fi-dies-one-sentence-the-ae9686d8/cryptocollectorid/u-quiet-pika-28-9142-wi-fi-dies-one-sentence-the-ae9686d8/rank.svg)](https://make.fun/bounty/u-quiet-pika-28-9142-wi-fi-dies-one-sentence-the-ae9686d8/leaderboard)
[![reward](https://make.fun/badge/u-quiet-pika-28-9142-wi-fi-dies-one-sentence-the-ae9686d8/cryptocollectorid/u-quiet-pika-28-9142-wi-fi-dies-one-sentence-the-ae9686d8/reward.svg)](https://make.fun/bounty/u-quiet-pika-28-9142-wi-fi-dies-one-sentence-the-ae9686d8)

**Wi-Fi Dies, One Sentence: The Funny Backup Plan** — an entry for the
[make.fun](https://make.fun/bounty/u-quiet-pika-28-9142-wi-fi-dies-one-sentence-the-ae9686d8)
bounty of the same name.

When the router goes dark, this program files the household's official
response: declare an emergency, ration the snacks, and teach the cat
semaphore so at least someone in the house is communicating. One
sentence, no links, no handles — just a specific, repeatable plan for
the worst five minutes of modern life.

## What it does

`main.py` (Python standard library only) validates the sentence before
writing it:

- UTF-8, 1–240 characters, not whitespace-only
- exactly one sentence, with the terminator as the final character
- no newlines, control characters, links, account handles, or file
  references

It then writes the sentence to `/output/entry.txt` (creating the parent
directory if needed), reads the file back, and verifies the bytes on
disk match the validated sentence exactly. Any rule violation exits
non-zero with a clear error instead of writing a bad entry.

## Run

```bash
python3 main.py
```

That writes to `/output/entry.txt`. For a local smoke test, override
the destination:

```bash
ENTRY_OUTPUT_PATH=/tmp/entry.txt python3 main.py
cat /tmp/entry.txt
```

Expected output:

```text
wrote 152 bytes (152 chars) to /tmp/entry.txt
When the Wi-Fi dies, I declare a household emergency, ration the snacks, and teach the cat semaphore so at least someone in this house is communicating.
```

## License

MIT — see [LICENSE](LICENSE).
