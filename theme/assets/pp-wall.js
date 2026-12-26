/* pp-wall.js: "The gate on the wall", Parapeet's 3D scene (landing page and phrasebook), on ND.stage (nd-stage.js).
   Two budgies on a parapet: you (blue) and the person you are talking to. The mood sets how far apart they stand, how
   they hold themselves and what the other one wears; the little gate between them is shut for vous / usted / Lei and
   open for tu. Ten flowerpots, one per mood, stand in front: tap one to say the phrase in that mood. How high a plant
   stands is `grow` (0..1): the learner's own mastery in the phrasebook, an example on the landing page.
     var w = PP.wall(node, {onPick: fn(moodKey), onBird: fn()});  w.set({mood, reg, word, grow: {key: 0..1}});  w.destroy();
   The same moods are real buttons in the page (Components/Wall), so the canvas is never the only way. */
(function () {
  'use strict';
  var PP = window.PP = window.PP || {};
  // gap: distance from the gate; me/you: [lean forward, look up(+)/down(-), wings 0..1, bounce, sideways tilt]
  var POSE = {
    Basic: { gap: 1.3, me: [0.02, 0, 0, 0.25, 0], you: [0.02, 0, 0, 0.2, 0], prop: 'none', tone: 0xf2c531 },
    Colleague: { gap: 1.2, me: [0.1, 0.05, 0.12, 0.35, 0], you: [0.08, 0, 0, 0.3, 0.08], prop: 'mug', tone: 0x6cc24a },
    Client: { gap: 1.6, me: [0.26, -0.05, 0.1, 0.12, 0], you: [-0.04, 0.05, 0, 0.12, 0], prop: 'case', tone: 0x8fd0c6 },
    Boss: { gap: 2.15, me: [0.42, -0.12, 0, 0.05, 0], you: [-0.14, 0.12, 0, 0.05, 0], prop: 'crown', tone: 0xf4f1e4 },
    Agressive: { gap: 1.85, me: [-0.12, 0, 0.45, 0.08, 0], you: [0.34, 0.05, 0.9, 2.4, 0], prop: 'flame', tone: 0xe8613c },
    Frustrated: { gap: 1.6, me: [0.02, 0, 0.2, 0.08, 0], you: [0.16, -0.1, 0.3, 1.1, -0.08], prop: 'cloud', tone: 0xd99a4a },
    Sad: { gap: 0.62, me: [0.14, -0.08, 0.5, 0.1, 0.1], you: [0.24, -0.5, 0, 0.06, 0], prop: 'umbrella', tone: 0x9db4d8 },
    Lover: { gap: 0.44, me: [0.12, 0, 0.1, 0.22, 0.2], you: [0.12, 0, 0.1, 0.22, 0.2], prop: 'heart', tone: 0xf39ac0 },
    Impressed: { gap: 1.05, me: [-0.06, 0.32, 0.75, 1.2, 0], you: [-0.1, 0.16, 0.1, 0.2, 0], prop: 'star', tone: 0xf2c531 },
    Stupid: { gap: 0.95, me: [0.1, 0.1, 0.9, 2.0, 0.34], you: [0, 0.1, 0.6, 1.7, -0.3], prop: 'hat', tone: 0xb58af0 }
  };

  PP.wall = function (node, opts) {
    var state = { mood: 'Basic', reg: '', word: '', grow: {} }, stage = null, live = null, off = false;
    var tones = (PP.TONES && PP.TONES.length ? PP.TONES : []);

    function build(ctx) {
      var T = ctx.THREE, scene = ctx.scene, cam = ctx.camera, small = ctx.small;
      var ink = ctx.color('--c-ink', '#1e2a5a'), dark = ink.r + ink.g + ink.b > 1.6;
      ctx.renderer.shadowMap.enabled = true; ctx.renderer.shadowMap.type = T.PCFSoftShadowMap;
      function mat(c, rough, extra) { return new T.MeshStandardMaterial(Object.assign({ color: c, roughness: rough == null ? 0.8 : rough }, extra || {})); }
      function mesh(g, m, x, y, z, parent) {
        var o = new T.Mesh(g, m); o.position.set(x || 0, y || 0, z || 0); o.castShadow = true; o.receiveShadow = true;
        (parent || scene).add(o); return o;
      }
      function ball(r, m, x, y, z, p, sx, sy, sz) { var o = mesh(new T.SphereGeometry(r, r > 0.25 ? 48 : 20, r > 0.25 ? 36 : 14), m, x, y, z, p); o.scale.set(sx || 1, sy || 1, sz || 1); return o; }

      scene.add(new T.HemisphereLight(dark ? 0xbfe6d2 : 0xffffff, dark ? 0x1c3a2a : 0xcfe3b4, dark ? 1.5 : 1.9));
      var sun = new T.DirectionalLight(dark ? 0xd8e8ff : 0xfff1cf, dark ? 2.0 : 2.6);
      sun.position.set(-4, 7, 6); sun.castShadow = true;
      sun.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048);
      Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 5, bottom: -4, near: 1, far: 20 }); sun.shadow.radius = 5; sun.shadow.bias = -0.0006;
      scene.add(sun);

      // the parapet: two courses of stones under a coping, and a shelf for the pots
      var stone = dark ? [0x5d6f63, 0x687b6d, 0x55665b] : [0xd9cfb4, 0xe4dbc3, 0xcfc4a6], copeM = mat(dark ? 0x7d9182 : 0xefe7d2, 0.9);
      var wall = new T.Group(); scene.add(wall);
      for (var row = 0; row < 3; row++) {
        for (var c = -6; c <= 6; c++) {
          var w = 0.94, x = c * 0.98 + (row % 2 ? 0.49 : 0);
          var s = mesh(new T.BoxGeometry(w, 0.44, 1.1), mat(stone[(c * 7 + row * 5 + 70) % 3], 0.95), x, -0.42 - row * 0.48, -0.05 + ((c * 13 + row) % 3) * 0.018, wall);
          s.castShadow = false;
        }
      }
      mesh(new T.BoxGeometry(13.6, 0.17, 1.5), copeM, 0, -0.09, 0, wall);
      mesh(new T.BoxGeometry(9.4, 0.13, 0.95), copeM, 0, -1.12, 0.98, wall);
      // ivy at both ends
      var leafM = [mat(0x2e9e4f, 0.7), mat(0x46b35d, 0.7), mat(0x1f7d3e, 0.7)], leafG = new T.SphereGeometry(0.17, 10, 8);
      for (var i = 0; i < (small ? 34 : 60); i++) {
        var side = i % 2 ? 1 : -1, t = (i * 0.618) % 1, u = (i * 0.381) % 1;
        var lf = mesh(leafG, leafM[i % 3], side * (4.75 + t * 1.5), 0.02 - u * 1.4, 0.62 + ((i * 0.27) % 1) * 0.2);
        lf.scale.set(1, 0.72, 0.3); lf.rotation.set(0.3 * t, 0.5 * (u - 0.5), t * 6);
      }

      // a budgie; its feet are at the origin and it looks along +x
      function budgie(body, belly, wing, cere) {
        var g = new T.Group(), hip = new T.Group(); g.add(hip); hip.position.y = 0.16;
        var bm = mat(body, 0.72), wm = mat(wing, 0.72), beM = mat(belly, 0.75), face = mat(0xfaf6e6, 0.75), navy = mat(0x1e2a5a, 0.4);
        ball(0.42, bm, 0, 0.5, 0, hip, 0.86, 1.18, 0.82).rotation.z = -0.24;
        ball(0.33, beM, 0.14, 0.46, 0, hip, 0.86, 1.18, 0.86).rotation.z = -0.2;
        var tail = mesh(new T.ConeGeometry(0.17, 1.0, 12), wm, -0.52, 0.13, 0, hip); tail.rotation.z = 2.05; tail.scale.z = 0.45;
        var head = new T.Group(); head.position.set(0.12, 1.0, 0); hip.add(head);
        ball(0.3, face, 0.05, 0.08, 0, head);   // clearly in front of the cap, so the two meet in a clean line
        ball(0.33, bm, -0.05, 0.1, 0, head);
        for (var b = 0; b < 3; b++) {
          var band = mesh(new T.TorusGeometry(0.332 - b * b * 0.012 - b * 0.012, 0.013, 6, 32, Math.PI), wm, -0.06 - b * 0.075, 0.1, 0, head);
          band.rotation.y = Math.PI / 2; band.castShadow = false;
        }
        var beak = ball(0.095, mat(0xffc23a, 0.45), 0.35, 0.03, 0, head, 0.8, 1.25, 0.75); beak.rotation.z = 0.28;
        ball(0.055, mat(cere, 0.5), 0.325, 0.14, 0, head, 0.9, 0.7, 1.4);
        [-1, 1].forEach(function (k) {
          function on(x, y) { return k * Math.sqrt(Math.max(0, 0.09 - (x - 0.05) * (x - 0.05) - (y - 0.08) * (y - 0.08))); }   // on the skin of the face
          ball(0.055, navy, 0.19, 0.13, on(0.19, 0.13) * 0.95, head); ball(0.018, new T.MeshBasicMaterial({ color: 0xffffff }), 0.215, 0.155, on(0.215, 0.155) + 0.035 * k, head).castShadow = false;
          ball(0.05, mat(0x6a7be0, 0.6), 0.15, -0.06, on(0.15, -0.06), head, 1, 0.75, 0.45);
          ball(0.022, navy, 0.21, -0.12, on(0.21, -0.12), head); ball(0.022, navy, 0.25, -0.1, on(0.25, -0.1) * 0.9, head);
        });
        var wings = [-1, 1].map(function (k) {
          var p = new T.Group(); p.position.set(-0.04, 0.78, 0.3 * k); hip.add(p);
          var a = ball(0.3, wm, -0.12, -0.3, 0.02 * k, p, 0.72, 1.35, 0.3); a.rotation.z = -0.42;
          p.userData.k = k; return p;
        });
        [-1, 1].forEach(function (k) {
          mesh(new T.CylinderGeometry(0.025, 0.025, 0.2, 8), mat(0xf0a35e, 0.6), 0.02, 0.1, 0.12 * k, g);
          ball(0.055, mat(0xf0a35e, 0.6), 0.07, 0.02, 0.12 * k, g, 1.7, 0.5, 1);
        });
        scene.add(g);
        return { g: g, hip: hip, head: head, wings: wings, body: bm, belly: beM, wing: wm, p: [0, 0, 0, 0, 0], x: 0, seed: body % 7 };
      }
      var me = budgie(0x36bfda, 0x93e4f3, 0x1c7fa3, 0x9b8ae6), you = budgie(0xf2c531, 0xfbe89a, 0x3d8f3f, 0xc98a5a);
      you.g.rotation.y = Math.PI;

      // what the other one wears or holds
      var props = {}, gold = mat(0xf4c02f, 0.35, { metalness: 0.35 });
      function prop(name, parent, x, y, z) { var g = new T.Group(); g.position.set(x, y, z); parent.add(g); g.visible = false; props[name] = g; return g; }
      (function () {
        var g = prop('crown', you.head, -0.03, 0.38, 0), r = 0.17;
        mesh(new T.CylinderGeometry(r, r * 0.92, 0.1, 20, 1, true), Object.assign(gold.clone(), { side: T.DoubleSide }), 0, 0, 0, g);
        for (var i = 0; i < 6; i++) { var a = i / 6 * 6.283; mesh(new T.ConeGeometry(0.05, 0.13, 8), gold, Math.cos(a) * r, 0.1, Math.sin(a) * r, g); ball(0.022, mat(0xe5484d, 0.3), Math.cos(a) * r, 0.17, Math.sin(a) * r, g); }
        g = prop('mug', you.g, 0.5, 0.13, 0.32); mesh(new T.CylinderGeometry(0.12, 0.1, 0.24, 20), mat(0x2f7fe0, 0.4), 0, 0, 0, g);
        mesh(new T.CylinderGeometry(0.1, 0.1, 0.02, 20), mat(0x5a3218, 0.4), 0, 0.12, 0, g); mesh(new T.TorusGeometry(0.07, 0.02, 8, 16), mat(0x2f7fe0, 0.4), 0.14, 0, 0, g);
        g = prop('case', you.g, 0.42, 0.18, 0.42); mesh(new T.BoxGeometry(0.46, 0.32, 0.14), mat(0x7a4a24, 0.55), 0, 0, 0, g);
        mesh(new T.TorusGeometry(0.075, 0.018, 8, 16, Math.PI), mat(0x4d2d14, 0.5), 0, 0.16, 0, g); mesh(new T.BoxGeometry(0.06, 0.06, 0.16), gold, 0, 0.05, 0, g);
        g = prop('flame', you.head, -0.04, 0.42, 0);
        [[0, 0.1, 0.13, 0.42, 0xf0502c], [0.1, 0.04, 0.09, 0.28, 0xff9a2e], [-0.1, 0.03, 0.09, 0.26, 0xff9a2e]].forEach(function (f) { mesh(new T.ConeGeometry(f[2], f[3], 12), mat(f[4], 0.5, { emissive: f[4], emissiveIntensity: 0.55 }), f[0], f[1], 0, g); });
        g = prop('cloud', you.g, 0, 1.95, 0); var cm = mat(dark ? 0x9aa7b8 : 0x7c8798, 0.95);
        [[0, 0, 0.24], [0.24, -0.03, 0.18], [-0.24, -0.03, 0.19], [0.08, 0.12, 0.18]].forEach(function (b) { ball(b[2], cm, b[0], b[1], 0, g, 1, 0.85, 0.9); });
        var bolt = mesh(new T.ConeGeometry(0.05, 0.3, 4), mat(0xffd21f, 0.4, { emissive: 0xffb300, emissiveIntensity: 0.6 }), 0.05, -0.3, 0, g); bolt.rotation.z = Math.PI + 0.2;
        g = prop('umbrella', me.g, 0.42, 0.95, 0.26); var um = new T.SphereGeometry(0.95, 28, 10, 0, 6.2832, 0, 1.15);
        mesh(um, mat(0x4f74b0, 0.6, { side: T.DoubleSide }), 0, 0.42, 0, g).scale.y = 0.75; mesh(new T.CylinderGeometry(0.02, 0.02, 1.5, 8), mat(0x7a5a32, 0.6), 0, 0.4, 0, g);
        ball(0.04, gold, 0, 1.16, 0, g);
        g = prop('heart', scene, 0, 2.0, 0); var hs = new T.Shape(); hs.moveTo(0, -0.24); hs.bezierCurveTo(-0.42, 0.06, -0.24, 0.36, 0, 0.16); hs.bezierCurveTo(0.24, 0.36, 0.42, 0.06, 0, -0.24);
        mesh(new T.ExtrudeGeometry(hs, { depth: 0.09, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 3 }), mat(0xe0407f, 0.35), 0, 0, -0.05, g);
        g = prop('star', you.g, 0, 2.0, 0); var ss = new T.Shape(); for (var k = 0; k < 10; k++) { var rr = k % 2 ? 0.12 : 0.27, an = k / 10 * 6.283 + 1.571; ss[k ? 'lineTo' : 'moveTo'](Math.cos(an) * rr, Math.sin(an) * rr); }
        mesh(new T.ExtrudeGeometry(ss, { depth: 0.07, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2 }), gold, 0, 0, -0.04, g);
        g = prop('hat', me.head, -0.04, 0.36, 0); mesh(new T.ConeGeometry(0.17, 0.44, 20), mat(0x8a55d6, 0.5), 0, 0.18, 0, g); ball(0.06, mat(0xffc83d, 0.6), 0, 0.42, 0, g);
        [0.06, 0.18].forEach(function (y) { var t = mesh(new T.TorusGeometry(0.155 - y * 0.35, 0.018, 8, 20), mat(0x36bfda, 0.5), 0, y, 0, g); t.rotation.x = Math.PI / 2; });
      })();

      // the garden gate: a sign that says which "you" it is, and a door that is shut for the formal one
      var gate = new T.Group(); scene.add(gate); gate.position.set(0, 0, -0.55);
      var wood = mat(dark ? 0xa9784a : 0xb9824c, 0.8), paint = mat(0xffffff, 0.6);
      [-0.62, 0.62].forEach(function (x) { mesh(new T.BoxGeometry(0.12, 2.5, 0.12), wood, x, 1.25, -0.06, gate); ball(0.1, wood, x, 2.56, -0.06, gate); });
      var signC = document.createElement('canvas'); signC.width = 512; signC.height = 192;
      var signT = new T.CanvasTexture(signC); signT.colorSpace = T.SRGBColorSpace; signT.anisotropy = 4;
      mesh(new T.BoxGeometry(1.5, 0.56, 0.08), [wood, wood, wood, wood, new T.MeshStandardMaterial({ map: signT, roughness: 0.7 }), wood], 0, 2.42, 0.02, gate);
      var hinge = new T.Group(); hinge.position.set(-0.56, 0, 0.06); gate.add(hinge);
      for (i = 0; i < 5; i++) { var pk = mesh(new T.BoxGeometry(0.15, 0.92 + (i % 2 ? 0 : 0.1), 0.05), paint, 0.12 + i * 0.235, 0.5, 0, hinge); pk.castShadow = true; }
      mesh(new T.BoxGeometry(1.14, 0.08, 0.05), paint, 0.58, 0.3, 0.04, hinge); mesh(new T.BoxGeometry(1.14, 0.08, 0.05), paint, 0.58, 0.72, 0.04, hinge);
      function sign(word, reg) {
        var g = signC.getContext('2d'), col = reg === 'formal' ? '#26346f' : reg === 'familiar' ? '#1e7a3a' : reg === 'mixed' ? '#a86400' : '#56607f';
        g.fillStyle = '#fffdf3'; g.fillRect(0, 0, 512, 192); g.strokeStyle = col; g.lineWidth = 12; g.strokeRect(12, 12, 488, 168);
        g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; var px = 112;
        do { g.font = '700 ' + px + 'px Fredoka, Nunito, sans-serif'; px -= 6; } while (g.measureText(word).width > 440 && px > 30);
        g.fillText(word, 256, 102); signT.needsUpdate = true;
      }

      // ten pots
      var pots = [], potG = new T.CylinderGeometry(0.27, 0.19, 0.4, 24), rimG = new T.CylinderGeometry(0.3, 0.3, 0.09, 24), petalG = new T.SphereGeometry(0.1, 12, 10);
      tones.forEach(function (t, n) {
        var g = new T.Group(), m = mat(new T.Color(t.colour), 0.55); g.position.set((n - 4.5) * 0.86, -1.055, 1.02); scene.add(g);
        mesh(potG, m, 0, 0.2, 0, g); mesh(rimG, m, 0, 0.4, 0, g); mesh(new T.CylinderGeometry(0.26, 0.26, 0.02, 20), mat(0x4a3423, 1), 0, 0.445, 0, g);
        var plant = new T.Group(); plant.position.y = 0.45; g.add(plant);
        var stem = mesh(new T.CylinderGeometry(0.025, 0.035, 1, 8), leafM[2], 0, 0.5, 0, plant);
        var leaves = [-1, 1].map(function (k) { var l = ball(0.15, leafM[1], 0.13 * k, 0.4, 0, plant, 1.1, 0.35, 0.55); l.rotation.z = 0.5 * k; return l; });
        var bloom = new T.Group(); plant.add(bloom);
        for (var p = 0; p < 7; p++) { var a = p / 7 * 6.283, pt = mesh(petalG, m, Math.cos(a) * 0.125, Math.sin(a) * 0.125, 0, bloom); pt.scale.z = 0.5; }
        ball(0.075, mat(0xffd65a, 0.6), 0, 0, 0.04, bloom); bloom.rotation.x = -0.25;
        var ring = mesh(new T.TorusGeometry(0.36, 0.035, 10, 36), mat(new T.Color(t.colour), 0.4, { emissive: new T.Color(t.colour), emissiveIntensity: 0.35 }), 0, 0.03, 0, g); ring.rotation.x = Math.PI / 2; ring.visible = false;
        var hit = new T.Mesh(new T.BoxGeometry(0.84, 1.5, 0.8), new T.MeshBasicMaterial({ visible: false })); hit.position.y = 0.6; hit.userData.mood = t.key; g.add(hit); ctx.pickables.push(hit);
        pots.push({ key: t.key, g: g, stem: stem, leaves: leaves, bloom: bloom, ring: ring, v: 0.02, lift: 0 });
      });
      [me, you].forEach(function (b) { var hit = new T.Mesh(new T.BoxGeometry(1, 1.6, 0.8), new T.MeshBasicMaterial({ visible: false })); hit.position.y = 0.8; hit.userData.bird = true; b.g.add(hit); ctx.pickables.push(hit); });

      var gateNow = 0, tmp = new T.Color(), last = '';
      function ease(a, b, k) { return a + (b - a) * k; }
      function birdFrame(b, want, x, face, t, k) {
        for (var i = 0; i < 5; i++) b.p[i] = ease(b.p[i], want[i], k);
        b.x = ease(b.x, x, k); b.g.position.x = b.x;
        var p = b.p, hop = Math.abs(Math.sin(t * (1.5 + p[3] * 2.2) + b.seed)) * 0.055 * p[3];
        b.g.position.y = 0; b.hip.position.y = 0.16 + hop;
        b.hip.rotation.z = -p[0]; b.hip.rotation.x = p[4] * face;
        b.head.rotation.z = p[0] * 0.7 + p[1] + Math.sin(t * 1.3 + b.seed) * 0.04; b.head.rotation.y = 0.32 * face + Math.sin(t * 0.7 + b.seed * 2) * 0.1;
        b.head.rotation.x = p[4] * 0.5 * face;
        b.wings.forEach(function (w) { w.rotation.x = -w.userData.k * (p[2] * 1.15 + Math.sin(t * (5 + p[3] * 3)) * 0.12 * Math.min(1, p[3]) * (p[2] > 0.2 ? 1 : 0.15)); });
      }
      function frame(t, dt) {
        var pose = POSE[state.mood] || POSE.Basic, k = live.snap ? 1 : 1 - Math.pow(0.0025, dt), key = state.mood + '|' + state.reg + '|' + state.word;
        if (ctx.still) { k = 1; t = 0.6; }
        if (key !== last) {
          last = key; sign(state.word || '...', state.reg);
          Object.keys(props).forEach(function (n) { props[n].visible = n === pose.prop; });
        }
        birdFrame(me, pose.me, -pose.gap, 1, t, k); birdFrame(you, pose.you, pose.gap, -1, t, k);
        tmp.setHex(pose.tone); you.body.color.lerp(tmp, k); tmp.lerp(new T.Color(0xffffff), 0.45); you.belly.color.lerp(tmp, k);
        gateNow = ease(gateNow, state.reg === 'formal' ? 1 : state.reg === 'familiar' ? 0 : 0.45, k);
        hinge.rotation.y = -(1 - gateNow) * 1.3;   // 1 = shut, across the gateway
        pots.forEach(function (p, n) {
          var on = p.key === state.mood, g = Math.max(0, Math.min(1, state.grow[p.key] || 0));
          p.v = ease(p.v, g, k); p.lift = ease(p.lift, on ? 1 : 0, k);
          var h = 0.12 + p.v * 0.62, sw = Math.sin(t * 1.1 + n) * 0.04 * p.v;
          p.stem.scale.y = h; p.stem.position.y = h / 2; p.leaves.forEach(function (l) { l.position.y = h * 0.55; var s = 0.45 + p.v * 0.7; l.scale.set(1.1 * s, 0.35 * s, 0.55 * s); });
          p.bloom.position.y = h + 0.05; p.bloom.scale.setScalar(0.32 + p.v * 1.0); p.bloom.rotation.z = sw;
          p.g.position.y = -1.055 + p.lift * 0.09; p.ring.visible = on;
        });
        if (props.heart.visible) { props.heart.scale.setScalar(0.85 + Math.sin(t * 3) * 0.07); props.heart.rotation.y = Math.sin(t) * 0.35; }
        if (props.star.visible) props.star.rotation.y = Math.sin(t * 1.2) * 0.6;
      }
      function resize(w, h) {
        var a = w / h, dist = Math.max(8.6, 8.8 / (2 * Math.tan(cam.fov * Math.PI / 360) * a) + 1.2);
        cam.position.set(1.1, 1.55, dist); cam.lookAt(0, 0.62, 0);
      }
      function hover(e) {
        var r = node.getBoundingClientRect(), ray = new T.Raycaster();
        ray.setFromCamera(new T.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), cam);
        node.style.cursor = ray.intersectObjects(ctx.pickables).length ? 'pointer' : '';
      }
      node.addEventListener('pointermove', hover);
      return {
        frame: frame, resize: resize,
        pick: function (o) { if (o.userData.mood && opts.onPick) opts.onPick(o.userData.mood); else if (o.userData.bird && opts.onBird) opts.onBird(); },
        dispose: function () { node.removeEventListener('pointermove', hover); }
      };
    }

    function start() { live = { snap: false }; if (window.ND && tones.length) stage = ND.stage(node, { build: build, fov: 32 }); }
    var watch = new MutationObserver(function () { if (off) return; if (stage) stage.dispose(); start(); });
    watch.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    start();
    return {
      set: function (s) { Object.keys(s || {}).forEach(function (k) { state[k] = s[k]; }); node.setAttribute('data-mood', state.mood); node.setAttribute('data-reg', state.reg); if (stage) stage.redraw(); },
      destroy: function () { off = true; watch.disconnect(); if (stage) stage.dispose(); }
    };
  };
})();
