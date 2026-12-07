/* HF.interact - a thing falls, hits something, and what it hit changes and stays changed.
 *
 * The chain primitive (chain.js) let an element fall and neighbours react; the reaction had no relation to the hit, so
 * it read as random. This one declares the contact, and the consequence is what the viewer reads afterwards: the thing
 * that was hit gives under the weight and stays down, its content reflows with it, its state changes, and the force
 * passes to whatever touches it next.
 *
 * Numbers from studio/reference-films/09_cream-flat-ui-story/study.md: the fall is 0.30 s accelerating (gravity, not
 * an ease-out arrival), the squash at contact is 0.12 s, a reaction starts 0.06-0.6 s after impact and takes 0.5-0.7 s.
 *
 * Declared by the scene as JSON, built by engine/hfbuild.py - a scene writes no animation code:
 *
 *   <script type="application/json" id="interaction">
 *   {"actor": "#chip", "fall": {"from": -720, "duration": 0.30}, "contact": "#card-m",
 *    "consequence": {"sink": 20,
 *                    "reflow": [{"el": "#card-m-label", "y": 20}],
 *                    "state":  [{"el": "#card-m", "fill": "accent", "duration": 0.18}],
 *                    "then":   [{"el": "#card-r", "topple": {"angle": 11, "delay": 0.10, "duration": 0.55}}]}}
 *   </script>
 */
(function () {
  var SETTLE = 0.12;       // squash at contact
  var SINK = 0.18;         // the thing that was hit gives under the weight
  var GRAVITY = "quad.in"; // accelerate in: what a falling object does

  function num(v, d) { return v === undefined || v === null ? d : Number(v); }

  // A named palette value resolves through the channel CSS, so a consequence can say "accent" instead of a hex.
  function ink(name) {
    var v = String(name);
    if (v.charAt(0) === '#') return v;
    var got = getComputedStyle(document.documentElement).getPropertyValue('--' + v).trim();
    return got || v;
  }

  function plan(spec) {
    var fall = num((spec.fall || {}).duration, 0.30);
    var cons = spec.consequence || {};
    var tail = cons.sink === undefined ? 0 : SINK;
    (cons.state || []).forEach(function (s) { tail = Math.max(tail, num(s.duration, 0.18)); });
    (cons.then || []).forEach(function (t) {
      var tt = t.topple || {};
      tail = Math.max(tail, num(tt.delay, 0.10) + num(tt.duration, 0.55));
    });
    return { fall: fall, consequence: Number(tail.toFixed(3)), duration: Number((fall + SETTLE + tail).toFixed(3)) };
  }

  function build(spec, tl) {
    var p = plan(spec);
    var fall = (spec.fall || {});
    var fd = num(fall.duration, 0.30);
    var from = num(fall.from, -720);
    var cons = spec.consequence || {};
    // the fall, then a two-part squash so the contact has a frame of its own
    tl.fromTo(spec.actor, { y: from }, { y: 0, duration: fd, ease: GRAVITY }, 0);
    tl.to(spec.actor, { scaleY: 0.94, scaleX: 1.05, duration: SETTLE / 2, ease: "power2.out" }, fd);
    tl.to(spec.actor, { scaleY: 1, scaleX: 1, duration: SETTLE / 2, ease: "power2.in" }, fd + SETTLE / 2);
    if (spec.shadow) {
      tl.fromTo(spec.shadow, { scale: 0.35, opacity: 0.06 }, { scale: 1, opacity: 0.20, duration: fd, ease: GRAVITY }, 0);
      tl.to(spec.shadow, { scale: 1.3, opacity: 0.06, duration: 0.34, ease: "power2.out" }, fd);
    }
    // the consequence that shows: what was hit gives, and does not come back
    if (cons.sink !== undefined) {
      tl.to(spec.contact, { y: "+=" + num(cons.sink, 0), duration: SINK, ease: "power2.out" }, fd);
    }
    (cons.reflow || []).forEach(function (r) {
      // content inside the thing that was hit travels with it, so nothing floats free of its container
      tl.to(r.el, { y: "+=" + num(r.y, num(cons.sink, 0)), duration: SINK, ease: "power2.out" }, fd);
    });
    (cons.state || []).forEach(function (s) {
      var at = fd + num(s.delay, 0);
      var d = num(s.duration, 0.18);
      if (s.fill) tl.to(s.el, { backgroundColor: ink(s.fill), duration: d, ease: "none" }, at);
      if (s.ink) tl.to(s.el, { color: ink(s.ink), duration: d, ease: "none" }, at);
      if (s.border) tl.to(s.el, { borderColor: ink(s.border), duration: d, ease: "none" }, at);
      if (s.opacity !== undefined) tl.to(s.el, { opacity: num(s.opacity, 1), duration: d, ease: "none" }, at);
    });
    (cons.then || []).forEach(function (t) {
      var tt = t.topple || {};
      var at = fd + num(tt.delay, 0.10);
      var d = num(tt.duration, 0.55);
      var angle = num(tt.angle, 10);
      tl.to(t.el, { rotate: angle, y: "+=" + num(tt.drop, Math.round(angle * 1.6)),
                    transformOrigin: "50% 100%", duration: d, ease: "power2.out" }, at);
    });
    return p;
  }

  function specFromDom() {
    if (window.INTERACTION_SPEC) return window.INTERACTION_SPEC;
    var el = document.getElementById("interaction");
    if (!el) return null;
    try { return JSON.parse(el.textContent); } catch (e) { return null; }
  }

  window.HF = window.HF || {};
  window.HF.interact = { plan: plan, build: build, specFromDom: specFromDom, SETTLE: SETTLE, SINK: SINK };
})();
