# What the style lock changed

The style was locked on 2026-12-10 on the film the owner approved («جامد جداً»). This page is the list: every path
that was added, rewritten, stamped or kept on purpose, with one line of why. `docs/STYLE_LOCK.md` holds the rules;
`projects/starter/style.json` holds the numbers; `docs/SFX_REGISTRY.md` holds the sounds.

## 2026-12-23 - cuts are legal at a beat boundary

| path | what changed and why |
| --- | --- |
| `docs/STYLE_LOCK.md` 2 | the heading and the rule were "Transitions: continuity, never a cut". Amended: a beat boundary may be a cut, the picture must change on the cut frame itself, the change must land within 200 ms (`gates/cut_overlap_gate.py`), and nothing may freeze beside a cut. Where a boundary is not a cut, the measured continuity window still applies unchanged. The intro sentence "this one never cuts" is gone. |
| `AGENTS.md` | the design line said "never a cut (STYLE_LOCK 2)"; it now says a cut is legal at a beat boundary and must land as a visible change within 200 ms. |

**Why.** On 2026-12-23 the owner watched the Muse film and said «مفيش كاتات خالص ف الفيديو صح راجعو كدا وقولي» and
then «الSFX بتاعت الكاتات محطوطه ع تغيرات المشاهد والمشروع المفروض معتمد علكاتات وكدا فا راجع الدنيا كدا وظبطها»: the
cut SFX already sat on the scene changes and the project is built on cuts. Asked directly, he answered
«ايوا انا اصلا مطلبتش نلغي الكاتات» - he never asked for cuts to be removed. The 2026-12-10 rejection the lock was
built on was of a cut followed by a frozen frame, and the lock read it as a rejection of cuts. It was not. The lock
was over-read; this entry records the correction rather than deleting the history.

**Source:** owner's Telegram messages to Instinct, 2026-12-23 00:43 (id 224301636), 01:37 (id 224692692) and 01:39 (id 224709959).

## Added

| path | why |
| --- | --- |
| `docs/STYLE_LOCK.md` | the style as measured rules: bands, transitions, captions, type, beats, voice. The first thing a film reads. |
| `docs/STYLE_LOCK_CHANGES.md` | this list. |
| `docs/SFX_REGISTRY.md` | one row per SFX placement with source URL, licence and event. A registry, not a policy: nothing here fixes which sound a future clip uses. Music is not covered. |
| `engine/locked/` (5 files) | the exact build chain that rendered the approved film, as the reference implementation of the locked style, plus the SFX placement script kept as an example. |
| `.gitignore` | frames, scratch output and wav files stay out of the repo: `projects/*/frames*` alone is 2.9 GB. |
| `out/2026-12-10-voice-note-mgraphics.mp4` | the approved film, per the repo rule that a finished mp4 is copied to `out/` at the root. |

## Rewritten

| path | what changed and why |
| --- | --- |
| `projects/starter/style.json` | the channel file now carries the locked style: `layout` bands with measured shares (card 36.46-56.41%, pill 71.46%), `fonts` with the two Cairo Black traps and the fallback face, the fixed four-size `type_scale`, `transitions` as a sequential cross-fade with the measured reference numbers, `caption` as karaoke with no on-screen punctuation, `beats` cut on pauses with the approved boundary list, `voiceover` with Achird and the master targets, and `audio_design` with music open and SFX pointing at the registry. The old eight-reference-film grammar (cut default, 132 px hero, caption at top) is preserved under `superseded_2026_12_10` with its numbers. |
| `AGENTS.md` | reading order now starts at `docs/STYLE_LOCK.md`; the design section quotes the locked sizes instead of the 132 px hero and says "never a cut"; the `projects/_starter` path is corrected to `projects/starter`, which is where the file actually is. |
| `README.md` | points at the style lock and the changes list; the starter paragraph describes the locked build instead of the old card-shrink handoff. |
| `docs/BEAT_CHECKLIST.md` | lines 3, 4, 7 and 15 replaced with the locked versions (85 px headline over the 728 px card, the four fixed sizes, the sequential cross-fade, per-boundary change instead of cut ratio) and a header note naming the supersession. The other eleven lines stand. |

## Archived

Moved to `docs/archive/` with a one-line header saying what superseded them and when. Their numbers are kept; nothing
in the reading path or in any build script points at the archive any more.

| path | why it left the reading path |
| --- | --- |
| `docs/archive/MOTION_RULES.md` (was `docs/MOTION_RULES.md`) | its M2, M11 and M14 assume a cut is a legal default, which the locked style forbids. The measurement behind each beat line is cited in `docs/STYLE_LOCK.md`. |
| `docs/archive/MOTION-SPEC.md` (was `docs/MOTION-SPEC.md`) | the 2026-12-09 measurement of eight reference films. It produced the locked numbers, so it is evidence, not spec. Nothing imports it. |

Pointers rewritten off the archive: `AGENTS.md`, `README.md`, `docs/BEAT_CHECKLIST.md`,
`docs/HYPERFRAMES_NOTES.md`.

## Deleted

Nothing was deleted from the repository: every file that conflicted either held a measurement the locked rules cite or
was imported by a build script. The two files deleted in the local sandbox (`projects/reel_ref_clone/film.html.bak3`,
a `.bak` copy of `film.html`) never existed in this repository, so there is no delete hunk here.

## Kept in place, on purpose

| path | why |
| --- | --- |
| `docs/SOUND.md` | it is the standard `gates/sound_gate.py` enforces and `engine/cues.py` and `engine/sfx.py` cite, so it is live machinery, not a style rule. Audio design is open: the gate governs a film that carries designed sound, and says nothing about the visual style. |
| `docs/STYLE_LOG.md` | read by `tools/style_check.py`. It is a record of shipped films; the "differ on every axis" premise now applies to content and motif, not to the locked grammar. |
| `projects/pilot_20s/` | an old-style pilot film. A film, not a rule, but it does not build the locked style. |
| `docs/MOTION_DEVICES.md`, `docs/PRIMITIVES.md`, `docs/SOURCING.md`, `docs/GATES.md`, `docs/TOOLCHAIN.md`, `docs/RENDER_NOTES.md`, `docs/HYPERFRAMES_NOTES.md` | measured notes on other reels and on the toolchain. Nothing in them conflicts. |
| `hyperframes/`, `skills/`, `content/*.json`, `make_video.py`, `gates/`, `tests/`, `fixtures/`, `APPLY.md`, `GITLOG.txt` | the other engine, its tooling and the process history. Untouched; `GITLOG.txt` still describes the old default in places. |
| `projects/_starter` | referenced by older docs but not present in the tree; the file is `projects/starter/style.json`. References corrected, no directory invented. |
| `docs/archive/MOTION-SPEC.md` | the 2026-12-09 eight-film measurement exists only in the working sandbox, not in this repository, so it arrives here as a new file in the archive. |

## The 2026-12-11 revision (the corrected film is the baseline)

The owner approved the corrected film («كدا بيرفكت يلا بقا بينا عايزك تحدث المشروع علي الاحداثيات دي كاخر اصدار
بلظبط حرفيا» and «فيديوهاتنا القايمه باستخدام المشروع تبقا كدا ونطورها اكتر واكثر مع الوقت»). What changed, and why.

### Added

| path | why |
| --- | --- |
| `library/` (stage, 7 components, registry, build.py, check.py, README, assets) | the components the corrected film built, taken apart from its own HTML: markup, effective CSS, timeline branch and a contract per component. This is the starting set a new film builds from. |
| `docs/RULES.md` | the eight rules about how the work is done, each with what enforces it. The style file holds the style; this holds the rules. |
| `docs/defects/register.json`, `docs/DEFECTS.md`, `tools/defects_md.py`, `gates/defects_gate.py` | one row per defect actually caught, with the symptom, the root cause and the guard that now prevents it. The page is generated from the register, and preflight fails while any row is open. |
| `gates/trigger_gate.py`, `gates/phrase_gate.py`, `gates/icon_gate.py` | the three classes the owner named, turned into checks that fail the build instead of notes in a report. |
| `gates/library_gate.py` | a film that uses a component kind which is neither in the library nor declared new fails: the look accumulates instead of resetting. |
| `gates/encode_gate.py` | the yuv420p/High pin is checked, and any other encoder call in the pipeline fails the build. |
| `gates/sfx_gate.py` | the SFX policy the owner stated: declared per film, with event, source and licence. |
| `projects/reel_ref_clone/gates/motion.json` | the two motion declarations the new gates measure (the play trigger, the record phrase). |
| `projects/reel_ref_clone/assets/icons/` | the vendored Lucide set the film uses, with its licence file. |

### Rewritten

| path | what changed and why |
| --- | --- |
| `docs/STYLE_LOCK.md` | 1b: the object replaces the fixed card, with the two boxes its CSS fixes. 2.3-2.5: the container enters with its first content, the caption change is a cut, and the frame never moves. 2.6: nothing animates before its trigger and a meter spans its phrase. 7: the SFX policy that is locked. 8: five more checks. |
| `gates/preflight.py` | takes `--project`, runs 14 gates including the five new ones, and no longer runs the deleted `sound_gate.py`. |
| `gates/run_all.py` | the fast set is now 15 gates: the new ones are in it, `sound_gate.py` is out. |
| `gates/icon_gate.py` | a project with no film html is a named pass instead of a red gate, so the fixture does not go red for having no film. |
| `docs/GATES.md` | the five new gates, and what replaced `sound_gate.py`. |
| `AGENTS.md`, `README.md` | reading order starts at the style lock, then the defects register and the rules, then the library. |

### Deleted

| path | why |
| --- | --- |
| `gates/sound_gate.py` | it required a fixed nine-family cue vocabulary and an `assets/sfx/library/MANIFEST.md` the repo has never contained, so it could only ever be red for the wrong reason. The owner's rule is the opposite («مفيش حاجة اسمها هما الاساس»): no canonical set, per-film choice with the source and licence recorded. `gates/sfx_gate.py` enforces that instead, and the craft checks it did keep (no cue in the head or tail, no stutter, gain range) live there. |

## 2026-12-12: the progress bar is gone

The owner stopped the shopping film with «كلو تمام بس شريط التقدم الي ف كل المشاهد م عايزو». The accent rule that
crossed every object read as a progress bar, so the device is removed rather than restyled, and it is removed from the
template as well as from the film.

| path | what changed and why |
| --- | --- |
| `docs/STYLE_LOCK.md` | new clause: «ممنوع أي شريط تقدم أو مؤشر طول في أي فيلم، بأي شكل». A thin flat bar whose length grows through a beat is banned; the object's own push is what is allowed instead. |
| `gates/no_progress_gate.py` | new gate: measures the delivered frames beat by beat for a flat bar 2-8 px tall whose length grows monotonically, and fails the film. Proved both ways: v3 fails in all four beats, v4 passes. |
| `gates/rail_gate.py` | deleted. It required a numbered step rail in every beat, which is the opposite of the rule. |
| `fixtures/two_beats/scenes/scene-01.html`, `scene-02.html` | the rail is out of the template's two beats. |
| `fixtures/negative/progress_rail/rail.mp4` | a rendered clip whose only content is a growing bar, so CI proves the gate still blocks. |
| `docs/MOTION_DEVICES.md` | D04, the numbered step rail, is retired by the owner's decision. |
| `library/README.md`, `library/build.py` | the shared frame is described without a rail. |
| `gates/preflight.py`, `gates/run_all.py`, `.github/workflows/preflight.yml` | the new gate is in preflight, in the heavy set of `run_all.py`, and in the CI step that requires a real negative to fail. |
