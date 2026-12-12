# chat_apps — Telegram or WhatsApp

Seven lines, the user's own words, one take. Nothing is built here yet: the voiceover is measured first, because the
owner's rule is that the finished voice is heard before anything is drawn (docs/STYLE_LOCK.md 6).

| file | what it is |
|---|---|
| `script/chat_apps.txt` | the seven lines, verbatim, one per line. This is the script: it is not rewritten for the film. |
| `voice.wav` | the take, Achird, Egyptian Arabic, at the pace it came out. Never sped up, slowed, cut or spliced. |
| `timing.json` | written by `timing.py`: the measured pauses, the seven line spans, and the word times inside each. |

    python3 timing.py voice.wav

A line boundary is the midpoint of a measured pause in the voice itself. Word times inside a line are distributed by
character weight, the same method as the locked film (docs/STYLE_LOCK.md 5). Nothing here guesses a time from a
character count alone.
