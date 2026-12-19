# Shot plan, wa_tg_v2 under the new style

One row per shot. Silhouette codes are STYLE.md 10.1; transitions are STYLE.md 5 and their durations come from
`style.tokens.json` `transition.T1..T6`. This plan is the template for the rest of the film, not a one-off.

| # | t | silhouette | primary mover | transition in (duration) | on-screen text | micro-interaction |
|---|---|---|---|---|---|---|
| 1 | 0.00–2.34 | A full-bleed | the OpenAI mark, cropped by the right edge, its aperture turning | T1 cut (0.00 s) | `ChatGPT` / `بقى مصري` | the voice bars under the wordmark ride the take |
| 2 | 2.34–4.33 | C asymmetric | camera viewfinder on the left third, focus brackets snapping to the subject | T2 scale-through (0.40 s) | `بيشوف` / `اللي قصادك` | brackets lock with a 2 px snap on the word |
| 3 | 4.33–7.66 | H type as image | the numeral `1` filling the frame, counting up on the word | T3 mask wipe (0.30 s) | `في نفس الثانية` / `1 ثانية` | the numeral lands on its syllable, no bounce |
| 4 | 7.66–11.14 | D diagonal split | the model name sliding along a 30° diagonal, the date chip crossing it | T1 cut (0.00 s) | `GPT-Live-1.2` / `18 ديسمبر` | the version dot lands last, one frame of accent |
| 5a | 11.14–13.36 | G edge-anchored | two light streaks on one axis, one running each way, passing at the centre | T3 mask wipe (0.30 s) | `full-duplex` / `سمع وكلام ورؤية` | the two heads meet on «full-duplex» and each leaves past the far edge on «معناها» |
| 5b | 13.36–14.22 | F radial/orbit | three arcs closing on the orb | T3 mask wipe (0.30 s) | `إنه` / `بيسمع` / `سمع` `الصوت جاي منك` | each arc brightens as it reaches the orb |
| 5c | 14.22–15.08 | C asymmetric | the orb off centre at x 760, three arcs leaving it | T3 mask wipe (0.30 s) | `ويتكلم` / `كلام` `بيرد في نفس اللحظة` | the orb shrinks to 0.72 as it speaks |
| 5d | 15.08–16.72 | D diagonal split | the diagonal beam crossing the orb | T3 mask wipe (0.30 s) | `ويشوف` / `الفيديو` / `رؤية` `وشايف الكادر` | the beam crosses the orb and the iris holds |
| 6 | 16.72–18.58 | E vertical stack | a single tick that fails to advance; everything else still | T6 handoff (0.00 s) | `مفيش دور مستني` / `0 انتظار` | the tick stalls on the word «مستني» |
| 7 | 18.58–21.28 | G edge-anchored | fifteen dots bleeding off the left edge, lighting one by one | T3 mask wipe (0.30 s) | `15 صوت` / `منهم مصري` | the fifteenth dot is the accent colour |
| 8 | 21.28–27.26 | H type as image | `41` filling the frame, scaling up on the number | T2 scale-through (0.40 s) | `41 صوت` / `في 11 لغة` | eleven ticks draw along the bottom edge |
| 9 | 27.26–31.68 | C asymmetric | two tier names on one third, the Quip chip typing itself on the other | T4 lateral push (0.33 s) | `Free / Go` / `نسخة Quip` | a caret types `Quip` letter by letter |
| 10 | 31.68–37.92 | E vertical stack | a highlight walking down three bands: Plus, Pro, Business | T1 cut (0.00 s) | `Plus / Pro / Business` / `النسخة الكاملة` / `الكاميرا` `مشاركة الشاشة` | each plan name ticks in on its word |
| 11 | 37.92–42.42 | D diagonal split | the selection ring travelling a diagonal across three voices | T3 mask wipe (0.30 s) | `Voice mode` / `اختار المصري` | a cursor moves to `مصري` and clicks it |
| 12 | 42.42–45.20 | A full-bleed | the comment field filling the frame, a caret writing the sentence | T6 handoff (0.00 s) | `النتيجة في كومنت` / typed `شوف النتيجة في الكومنت` | caret blinks, the send control answers with one pulse |

Silhouette rotation check: A C H D G F C D E G H C E D A — no two consecutive share a class, at least four classes in
every five, no class more than twice in any six. Shot 5 is four shots, not one, so it carries four signatures: G, F, C, D.
Cut gaps inside shot 5 are 2.22 / 0.86 / 0.86 / 1.64 s, so no two cuts are closer than the 0.40 s floor.

The four sub-shots of shot 5 keep one element (`.el.o5`): the cut between them reveals the same stage again rather than
bringing a new object in, so the four read as one handoff chain, not four unrelated pictures.

Handoffs (T6) at 6 and 12: the scan line becomes the stalled tick, and the selection ring becomes the send control.

## What a list looks like in this language (note, not built)

This is the design brief for the eleven shots, written down before any of them is built. The failure mode it exists to
prevent: a list beat turning back into a panel with a chip row. Plus / Pro / Business, Free / Go and the voice options
are exactly where that happens, because a row of short words is the easiest thing to put in a rounded rectangle.

- **A list is a sequence in the frame, not a stack inside a box.** Its items sit on the frame's own axes: one vertical
  axis on a third, a diagonal, or an arc. Nothing wraps them, so at 25% there is no edge to find.
- **One item is the subject at a time.** The others are quieter through contrast and size, not through being dimmed
  inside a container. The eye reads the current item first, then the set it belongs to.
- **The set's extent is carried by a measure, not a border.** A hairline the items stand on, or a tick that counts them.
  The measure is what says "there are three of these", and it costs no rectangle.
- **Items arrive on their own spoken word**, in order, 2 frames apart. A batch of items appearing at once is a table,
  not a sentence.
- **When the script says a number, the number is the picture.** `15` and `41` fill the frame; the items are the evidence
  placed around it, not a row of dots inside a card.
- **No chip, ever.** Two short words side by side sit on the same baseline in the same type scale, separated by space
  and weight. A rounded rectangle around a word is the card coming back one word at a time.
- **The list must touch two frame edges.** It runs off an edge or stands on a rule that does, so it belongs to the frame
  instead of floating in it.
