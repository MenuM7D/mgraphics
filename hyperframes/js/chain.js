/* HF.chain - one element falls onto others and they react.
 *
 * The missing primitive in this repo: until now every element animated on its own schedule, so nothing could
 * collide with anything and a scene could only move blocks into place. A chain declares an actor, what it falls
 * onto, and what each target does about it. The timing is the chain's, not the author's: the beat is as long as
 * the fall plus the slowest reaction plus a settle.
 *
 * Numbers are the ones measured in studio/reference-films/09_cream-flat-ui-story/study.md:
 *   fall        0.30 s, accelerating (gravity: quad.in, settling on the last frame)
 *   reaction    starts 0.06-0.60 s after impact, lasts 0.50-0.70 s
 *   settle      0.12 s squash at contact
 *   beat end    fall + slowest reaction + settle
 *
 * Declare it in the scene as JSON and it builds itself:
 *
 *   <script type="application/json" id="chain">
 *   {"actor": "#badge",
 *    "fall": {"from": -340, "duration": 0.30},
 *    "targets": [{"el": "#card-mid", "reaction": "tilt",     "delay": 0.06, "duration": 0.55},
 *                {"el": "#card-left", "reaction": "collapse", "delay": 0.30, "duration": 0.60}]}
 *   </script>
 *
 * engine/hfbuild.py reads the same block to set the beat's length, so the scene does not declare a duration.
 */
(function () {
  var SETTLE = 0.12;          // squash and release at contact
  var GRAVITY = "quad.in";    // accelerate in: what a falling object does, not an ease-out arrival

  function plan(spec) {
    var fall = spec.fall || {};
    var fallDur = fall.duration === undefined ? 0.30 : Number(fall.duration);
    var targets = (spec.targets || []).map(function (t) {
      return {
        el: t.el,
        kind: t.reaction || "tilt",
        delay: t.delay === undefined ? 0.06 : Number(t.delay),
        duration: t.duration === undefined ? 0.60 : Number(t.duration)
      };
    });
    var slowest = targets.reduce(function (m, t) { return Math.max(m, t.delay + t.duration); }, 0);
    return {
      fall: fallDur,
      from: fall.from === undefined ? -340 : Number(fall.from),
      targets: targets,
      duration: Number((fallDur + slowest + SETTLE).toFixed(3))
    };
  }

  function build(spec, tl) {
    var p = plan(spec);
    var at = 0;
    // the fall: gravity in, and a two-part squash so the contact has a frame of its own
    tl.fromTo(spec.actor, { y: p.from }, { y: 0, duration: p.fall, ease: GRAVITY }, at);
    tl.to(spec.actor, { scaleY: 0.94, scaleX: 1.04, duration: SETTLE / 2, ease: "power2.out" }, p.fall);
    tl.to(spec.actor, { scaleY: 1, scaleX: 1, duration: SETTLE / 2, ease: "power2.in" }, p.fall + SETTLE / 2);
    // The contact shadow is what makes the fall read as weight rather than as a slide: it is there before the object
    // arrives, tightens as it approaches, and releases on the impact frame.
    if (spec.shadow) {
      tl.fromTo(spec.shadow, { scale: 0.35, opacity: 0.06 }, { scale: 1, opacity: 0.20, duration: p.fall, ease: "quad.in" }, 0);
      tl.to(spec.shadow, { scale: 1.35, opacity: 0.05, duration: 0.38, ease: "power2.out" }, p.fall);
    }
    p.targets.forEach(function (t) {
      var start = p.fall + t.delay;      // the reaction begins after the impact, never with it
      if (t.kind === "tilt") {
        tl.to(t.el, { rotate: 13, y: 12, transformOrigin: "50% 100%", duration: t.duration, ease: "power2.out" }, start);
      } else if (t.kind === "collapse") {
        tl.to(t.el, { rotate: 76, y: 96, x: -18, transformOrigin: "50% 100%", duration: t.duration, ease: "power3.in" }, start);
      } else if (t.kind === "knock") {
        tl.to(t.el, { x: -86, rotate: -9, transformOrigin: "50% 100%", duration: t.duration, ease: "power3.out" }, start);
      } else if (t.kind === "squash") {
        tl.to(t.el, { scaleY: 0.88, duration: t.duration / 2, ease: "power2.out" }, start);
        tl.to(t.el, { scaleY: 1, duration: t.duration / 2, ease: "power2.in" }, start + t.duration / 2);
      }
    });
    return p;
  }

  function specFromDom() {
    // The build injects window.CHAIN_SPEC from the scene's JSON block, because a mounted composition does not keep
    // its <script type="application/json"> element in the document. The DOM lookup stays as a fallback for a scene
    // opened directly in a browser.
    if (window.CHAIN_SPEC) return window.CHAIN_SPEC;
    var el = document.getElementById("chain");
    if (!el) return null;
    try { return JSON.parse(el.textContent); } catch (e) { return null; }
  }

  window.HF = window.HF || {};
  window.HF.chain = { plan: plan, build: build, specFromDom: specFromDom, SETTLE: SETTLE, GRAVITY: GRAVITY };
})();
