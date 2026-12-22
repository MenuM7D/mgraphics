"""What each gate needs before it can measure anything.

A gate that cannot run is not a pass and not a silent skip: preflight reads this table, and a gate whose inputs are
not in the project prints why it stood down. Every gate file in gates/ must appear here; preflight fails on a gate
with no declaration, so a new gate cannot arrive without saying what it measures.

  "all"  every pattern must match at least one path in the project
  "any"  at least one of the groups must match completely (a gate that has two ways to measure)
  "stage" "source" runs off the repo alone, "render" needs a rendered film (build/hf or an mp4 in out/)
  "browser" the gate drives a browser, so the runner runs it alone: two browsers at once on a small runner is how a
            gate ends up reporting "could not sample the film" instead of a verdict
  "browser_if" the gate drives a browser only where this path exists. subject_gate reads a declaration on the mk.py
            path and needs no browser for it, but a built film it has to look at through Chrome. The source job runs
            it on the subjects that need no browser, the render job on the ones that do.

The owner's rule (2026-12-12): the fixture runs the gates that apply to it, and a gate that has never run on a real
film is a failure, not a footnote.
"""
NEEDS = {
    # the film-3 gates, carried in by the merge without a declaration: what each one reads, and which stage runs it.
    # A gate that reads only committed files runs in the source job; one that measures frames or the running page
    # runs where a film exists, and a browser gate runs alone.
    "asset_ink_gate.py":     {"all": ["film.html", "gates/declaration.json"]},
    "caption_line_gate.py":  {"all": ["caption_chunks.json"]},
    "glyph_gate.py":         {"all": ["film.html"]},
    "reason_gate.py":        {"all": ["film.html", "gates/declaration.json"]},
    "silhouette_gate.py":    {"all": ["film.html"]},
    "text_overlap_gate.py":  {"all": ["film.html", "gates/declaration.json"]},
    "hold_gate.py":          {"all": ["caption_chunks.json", "gates/declaration.json"]},
    "movers_gate.py":        {"all": ["build/motions.json"]},
    "cut_overlap_gate.py":   {"any": [["*.mp4"], ["out/*.mp4"]], "stage": "render"},
    "flash_gate.py":         {"all": ["build/timeline.json"], "stage": "render"},
    "still_gate.py":         {"all": ["build/timeline.json"], "stage": "render"},
    "pops_gate.py":          {"all": ["film.html", "gates/declaration.json"], "stage": "render"},
    "shot_enter_gate.py":    {"all": ["film.html", "gates/declaration.json"], "stage": "render"},
    "edge_clip_gate.py":     {"all": ["film.html", "build/timeline.json"], "stage": "render", "browser": True},
    "fill_gate.py":          {"all": ["film.html", "build/timeline.json"], "stage": "render", "browser": True},
    "frame_fit_gate.py":     {"all": ["film.html", "build/timeline.json"], "stage": "render", "browser": True},
    "safe_area_gate.py":     {"all": ["film.html", "build/timeline.json"], "stage": "render", "browser": True},
    "decoration_under_text_gate.py": {"all": ["film.html", "build/timeline.json"], "stage": "render", "browser": True},
    "voice_gate.py":         {"all": ["take.wav"], "any": [["build/mix.wav"]], "stage": "render"},
    # reads the project's own files, so it runs on a checkout with nothing built
    "absolute_path_gate.py": {"all": []},
    "assets_gate.py":        {"all": ["config.json"]},
    "band_gate.py":          {"all": ["build/timeline.json"], "any": [["build/hf/compositions"]]},
    "camera_gate.py":        {"all": ["scenes/*.html"]},
    "card_bounds.py":        {"all": ["build/hf/compositions"]},
    "centering_gate.py":     {"all": ["build/hf"], "stage": "render"},
    "clip_gate.py":          {"all": ["film.html", "build/timeline.json"], "stage": "render", "browser": True},
    "codedraw_gate.py":      {"all": []},
    "cue_family_gate.py":    {"all": ["build/motions.json"]},
    "cue_offset_gate.py":    {"all": ["build/motions.json", "build/mix-events.json", "build/mix.wav"]},
    "motion_cue_gate.py":    {"all": ["build/motions.json"]},
    "palette_gate.py":       {"all": ["sound/palette.json"]},
    "variety_gate.py":       {"all": ["build/motions.json"]},
    "ingest_gate.py":        {"all": []},
    "loudness_gate.py":      {"any": [["*.mp4"], ["out/*.mp4"]], "stage": "render"},
    # no line of narration runs over a still frame: measured on the delivered file and on its caption chunks
    "still_frame_gate.py":   {"any": [["*.mp4"], ["out/*.mp4"]], "stage": "render"},
    "sync_gate.py":          {"all": ["build/motions.json", "build/stems"]},
    "collision_gate.py":     {"all": ["film.html", "build/timeline.json"], "stage": "render", "browser": True},
    "element_collision_gate.py": {"all": ["film.html"], "stage": "render", "browser": True},
    # the three picture gates score a delivered film against the reference's own numbers, beat by beat, so they need a
    # film AND its beats. No subject in the repo carries both today (the golden pilot is a film without a beat
    # timeline, and a timeline in build/ is build output), which is why they stand down everywhere and why
    # docs/GATE_GAPS.md names the fixture they are waiting for instead of registering them in the coverage table.
    "vertical_balance_gate.py": {"all": ["build/timeline.json"], "any": [["*.mp4"], ["out/*.mp4"]], "stage": "render"},
    "layout_variety_gate.py":   {"all": ["build/timeline.json"], "any": [["*.mp4"], ["out/*.mp4"]], "stage": "render"},
    "static_tint_gate.py":      {"all": ["build/timeline.json"], "any": [["*.mp4"], ["out/*.mp4"]], "stage": "render"},
    # coverage reads the arrivals off the page and the sound off the film's own effects bus
    "sfx_coverage_gate.py":     {"all": ["film.html", "sound/sfx.wav"]},
    "contrast_gate.py":      {"any": [["build/timeline.json"], ["gates/declaration.json"]], "stage": "render"},
    "defects_gate.py":       {"all": []},
    "deliverable_gate.py":   {"all": ["build/timeline.json"], "any": [["out/*.mp4"], ["*.mp4"]], "stage": "render"},
    "empty_region.py":       {"all": ["config.json", "build/timeline.json"], "any": [["out/*.mp4"]], "stage": "render"},
    "encode_gate.py":        {"all": []},
    "grid_gate.py":          {"all": ["layout.json", "build/timeline.json"], "any": [["build/hf/compositions"]]},
    "handoff_gate.py":       {"all": ["build/timeline.json"], "any": [["build/hf/compositions"]]},
    # the three gates the flaw list asked for, one per class of defect
    "script_match_gate.py":  {"all": ["film.html"]},
    "single_state_gate.py":  {"all": ["film.html"]},
    "containment_gate.py":   {"all": ["film.html"], "stage": "render", "browser": True},
    "header_gate.py":        {"all": ["film.html"]},
    "icon_gate.py":          {"all": []},
    "inversion_gate.py":     {"all": ["scenes/*.html"]},
    "keyword_gate.py":       {"all": ["scenes/*.html"]},
    "library_gate.py":       {"all": ["gates/motion.json"]},
    "manifest_gate.py":      {"all": []},
    "motion_rate_gate.py":   {"all": ["gates/motion_rate.json"], "any": [["*.mp4"]], "stage": "render"},
    # the board a caption counts has to be countable on the picture: eleven lit cells for «١١ لغة», and the cell
    # the shot points at must read as off
    "language_board_gate.py": {"all": ["gates/language_board.json"], "any": [["*.mp4"], ["out/*.mp4"]], "stage": "render"},
    "no_state_gate.py":      {"all": ["scenes/*.html"]},
    "no_progress_gate.py":   {"any": [["*.mp4"], ["out/*.mp4"]], "stage": "render"},
    "object_chain_gate.py":  {"all": ["scenes/*.html"]},
    "object_gate.py":        {"all": ["film.html", "gates/objects.json"]},
    "phrase_gate.py":        {"all": ["film.html", "gates/motion.json"], "browser": True},
    "presence_gate.py":      {"all": ["build/timeline.json"], "any": [["build/hf"], ["out/*.mp4"]], "stage": "render"},
    "seek_gate.py":          {"all": [], "stage": "render", "browser": True},
    # sfx reads the declaration everywhere and, where a film exists, the delivered audio against the mix; loudness
    # measures nothing but a delivered film, so both stand down on a project with no picture to open
    "sfx_gate.py":           {"all": []},
    "loudness_gate.py":      {"any": [["*.mp4"], ["out/*.mp4"]], "stage": "render"},
    "sound_gate.py":         {"all": []},
    "sound_source_gate.py":  {"all": ["sound/cues.json"]},
    "strings_gate.py":       {"any": [["scenes/*.html"], ["film*.html"]]},
    "subject_gate.py":       {"any": [["build/hf/compositions"], ["config.json"]],
                              "browser_if": ["build/hf/compositions"]},
    "timing_gate.py":        {"all": ["build/timeline.json", "content/acts.json"]},
    # the gate decides for itself whether a film has anything to sync: captions with no measurement fail, no captions
    # is a skip. It needs only the built film to read.
    "word_sync_gate.py":     {"all": ["film.html", "alignment.json"]},
    # both score the delivered picture, so both are render-stage and stand down on a project with no film at all.
    # They read the reference numbers from the project's declaration or, failing that, the repo's own copy.
    "sentence_element_gate.py": {"all": ["alignment.json"], "any": [["*.mp4"], ["out/*.mp4"]], "stage": "render"},
    "visual_density_gate.py":   {"any": [["*.mp4"], ["out/*.mp4"]], "stage": "render"},
    "ink_gate.py":              {"any": [["*.mp4"], ["out/*.mp4"], ["build/frames/f00000.png"]], "stage": "render"},
    "word_shot_sync_gate.py":   {"all": ["alignment.json"], "any": [["*.mp4"], ["out/*.mp4"]], "stage": "render"},
    "trigger_gate.py":       {"all": ["film.html", "gates/motion.json"], "browser": True},
}
