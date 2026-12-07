# Voiceover gate fixtures

Real Achird output, kept so the gate's behaviour can be re-run instead of remembered.

| file | what it is | gate result (2026-12-07) |
| --- | --- | --- |
| `a3_latin_tts.wav` + `s3_latin_tts.txt` | the script written in the Latin convention, synthesised by Achird | pass: 86.1% of the script's letters matched, and all three Latin terms came back as themselves - `USB -C`, `MCP`, `AI` |
| `s1_latin.txt`, `s3_latin.txt` | the same two scripts in Latin, for the older audio that was recorded from Arabic letter names | fail: the terms come back as `يوز بيسي`, `mcb`, `الآي`, `المسيب` - the audio says the letter names |

Run one:

    python3 tools/script_diff.py tests/voiceover/a3_latin_tts.wav tests/voiceover/s3_latin_tts.txt

The two rows are the whole argument for the script convention: a term the voice says in Latin comes back as the
term, and a term spelled out in Arabic letter names comes back as Arabic, which the gate now fails on.
