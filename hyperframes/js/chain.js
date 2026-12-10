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

  // A reaction is a suggestion; the frame edge is not. Nothing in a film is ever cut by the frame edge by accident
  // (docs/STYLE_LOCK.md section 1). A card rotated 76 degrees about its bottom centre sweeps a corner past 1080 px, so
  // every reaction asks for the largest fraction of its angle and translate that keeps the whole transformed box
  // inside the frame.
  //
  // The box is read from layout (offsetWidth/offsetHeight walked up the offsetParent chain), not from
  // getBoundingClientRect: a rect is measured after ancestor transforms are applied, and at build time the beat host
  // is mounted inside a composition that may be scaled, which would make every reaction look like it does not fit.
  function layoutBox(el) {
    var x = 0, y = 0, n = el;
    while (n && n.nodeType === 1) {
      x += n.offsetLeft || 0; y += n.offsetTop || 0;
      n = n.offsetParent;
      if (n && n.id === "root") break;
    }
    return { left: x, top: y, width: el.offsetWidth, height: el.offsetHeight };
  }

  function frameSize() {
    var root = document.getElementById("root");
    return { w: Number(root && root.dataset.width) || 1080, h: Number(root && root.dataset.height) || 1920 };
  }

  function corners(r, deg, dx, dy) {
    var ox = r.left + r.width / 2, oy = r.top + r.height;     // transformOrigin: 50% 100%
    var t = deg * Math.PI / 180, c = Math.cos(t), sn = Math.sin(t);
    return [[r.left, r.top], [r.left + r.width, r.top], [r.left, r.top + r.height], [r.left + r.width, r.top + r.height]]
      .map(function (q) {
        var vx = q[0] - ox, vy = q[1] - oy;
        return [ox + vx * c - vy * sn + dx, oy + vx * sn + vy * c + dy];
      });
  }

  // A reaction has to clear the edge, not touch it: a box that lands exactly on 1080 reads as cut. MARGIN is the
  // breathing room a transformed element keeps from the frame edge.
  var MARGIN = 28;

  function fits(r, deg, dx, dy, f) {
    return corners(r, deg, dx, dy).every(function (q) {
      return q[0] >= MARGIN && q[0] <= f.w - MARGIN && q[1] >= MARGIN && q[1] <= f.h - MARGIN;
    });
  }

  // The pixels are the truth, not the corner maths. The bound applies the transform for real, reads the element's
  // rect back, and binary-searches the largest fraction that keeps that rect inside the frame with MARGIN to spare.
  // One readback pass per reaction at build time, cached in the returned numbers; nothing runs per frame.
  function bound(el, deg, dx, dy) {
    var root = document.getElementById("root") || document.body;
    var f = root.getBoundingClientRect();
    var prevT = el.style.transform, prevO = el.style.transformOrigin;
    el.style.transformOrigin = "50% 100%";
    function ok(m) {
      el.style.transform = "translate(" + (dx * m) + "px," + (dy * m) + "px) rotate(" + (deg * m) + "deg)";
      var r = el.getBoundingClientRect();
      return r.left >= f.left + MARGIN && r.right <= f.right - MARGIN &&
             r.top >= f.top + MARGIN && r.bottom <= f.bottom - MARGIN;
    }
    var res;
    if (ok(1)) { res = 1; }
    else {
      var lo = 0, hi = 1, m;
      for (var i = 0; i < 20; i++) { m = (lo + hi) / 2; if (ok(m)) { lo = m; } else { hi = m; } }
      res = lo;
    }
    el.style.transform = prevT; el.style.transformOrigin = prevO;
    if (res < 1 && typeof console !== "undefined" && console.warn) {
      console.warn("chain: " + (el.id || el.className) + " bounded to " + Math.round(res * 100) +
                   "% of its reaction so it stays inside the frame");
    }
    return { deg: deg * res, dx: dx * res, dy: dy * res };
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
        var tb = bound(t.el, 13, 0, 12);
        tl.to(t.el, { rotate: tb.deg, y: tb.dy, transformOrigin: "50% 100%", duration: t.duration, ease: "power2.out" }, start);
      } else if (t.kind === "collapse") {
        var cb = bound(t.el, 76, -18, 96);
        tl.to(t.el, { rotate: cb.deg, y: cb.dy, x: cb.dx, transformOrigin: "50% 100%", duration: t.duration, ease: "power3.in" }, start);
      } else if (t.kind === "knock") {
        var kb = bound(t.el, -9, -86, 0);
        tl.to(t.el, { x: kb.dx, rotate: kb.deg, transformOrigin: "50% 100%", duration: t.duration, ease: "power3.out" }, start);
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
