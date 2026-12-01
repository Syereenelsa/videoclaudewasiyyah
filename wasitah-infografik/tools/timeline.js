      const tl = gsap.timeline({ paused: true });
      const $ = (s) => document.querySelector(s);
      const $$ = (s) => Array.from(document.querySelectorAll(s));
      const NAVY = '#0F2647', GREEN = '#34B381', GOLD = '#E8AE3C';

      const IN = (s, t, o = {}) => tl.fromTo(s, { opacity: 0, x: o.x ?? 0, y: o.y ?? 40, scale: o.s ?? 0.96 },
        { opacity: 1, x: 0, y: 0, scale: 1, duration: o.d ?? 0.45, ease: o.e ?? 'power3.out', stagger: o.st ?? 0 }, t);
      const POP = (s, t, o = {}) => tl.fromTo(s, { opacity: 0, scale: o.s ?? 0.3, rotation: o.r ?? 0 },
        { opacity: 1, scale: 1, rotation: 0, duration: o.d ?? 0.5, ease: o.e ?? 'back.out(2.2)', stagger: o.st ?? 0 }, t);
      const OUT = (s, t, o = {}) => tl.to(s, { opacity: 0, y: o.y ?? -30, x: o.x ?? 0, duration: o.d ?? 0.3, ease: 'power2.in', stagger: o.st ?? 0 }, t);
      const HOLD = (s, v, t) => tl.fromTo(s, { opacity: v }, { opacity: v, duration: 0.01 }, t);
      const SMILE = (root, t) => { tl.to(root + ' .m-sad', { opacity: 0, duration: 0.2 }, t); tl.to(root + ' .m-happy', { opacity: 1, duration: 0.2 }, t); };
      const FROWN = (root, t) => { tl.to(root + ' .m-happy', { opacity: 0, duration: 0.2 }, t); tl.to(root + ' .m-sad', { opacity: 1, duration: 0.2 }, t); };
      const DRAW = (s, from, t, d) => tl.fromTo(s, { strokeDashoffset: from }, { strokeDashoffset: 0, duration: d, ease: 'power1.inOut' }, t);
      const COUNT = (s, a, b, t, d, f) => { const el = $(s); const o = { v: a };
        tl.to(o, { v: b, duration: d, ease: 'power2.out', onUpdate: () => { el.textContent = f(o.v); } }, t); };

      /* background drift */
      tl.fromTo('#grid', { x: 0, y: 0 }, { x: -80, y: -160, duration: DUR, ease: 'none' }, 0);
      tl.fromTo('#spot', { scale: 1 }, { scale: 1.12, duration: 6, yoyo: true, repeat: Math.max(1, Math.floor(DUR / 6) - 1), ease: 'sine.inOut' }, 0);

      /* captions: block slides in, then a highlighter sweeps each keyword */
      Object.keys(B).forEach((k) => {
        const cap = '#cap-' + k;
        if (k !== 'hook1') tl.fromTo(cap, { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.4, ease: 'power3.out' }, B[k]);
        $$(cap + ' .mk').forEach((m, i) => {
          const t = MK[k][i];
          tl.fromTo(m.querySelector('i'), { scaleX: 0 }, { scaleX: 1, duration: 0.28, ease: 'power2.out' }, t);
          if (m.classList.contains('hg')) tl.to(m.querySelector('b'), { color: NAVY, duration: 0.14 }, t + 0.08);
        });
        tl.to(cap, { opacity: 0, y: -16, duration: 0.22, ease: 'power2.in' }, E[k] - 0.24);
      });

      /* section progress */
      SECS.forEach((k, i) => {
        tl.fromTo('#seg' + i, { scaleX: 0 }, { scaleX: 1, duration: 0.5, ease: 'power2.out' }, B[k] + 0.05);
        if (i > 0) tl.fromTo('#slbl' + i, { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.35 }, B[k]);
        if (i + 1 < SECS.length) tl.to('#slbl' + i, { opacity: 0, duration: 0.18 }, B[SECS[i + 1]] - 0.2);
      });

      /* S1: family photo (on screen at frame 0); dad fades to an outline; key rack */
      tl.fromTo('#f1', { scale: 1.05 }, { scale: 1, duration: 2.0, ease: 'power2.out' }, 0);
      tl.to('#f1-dad', { opacity: 0.1, duration: 0.8, ease: 'power1.inOut' }, B.hook1 + 1.2);
      tl.fromTo('#f1-dadg', { opacity: 0 }, { opacity: 1, duration: 0.8 }, B.hook1 + 1.4);
      FROWN('#f1', B.hook1 + 1.9);
      tl.to('#f1', { y: -30, scale: 0.82, transformOrigin: '50% 0%', duration: 0.6, ease: 'power3.inOut' }, B.hook2);
      IN('#rack', B.hook2 + 0.25, { y: 60 });
      [['#k1', '110 24'], ['#k2', '260 24'], ['#k3', '410 24']].forEach(([s, o], i) => {
        tl.fromTo(s, { rotation: -14, svgOrigin: o }, { rotation: 12, svgOrigin: o, duration: 0.55, yoyo: true, repeat: 6, ease: 'sine.inOut' }, B.hook2 + 0.4 + i * 0.12);
      });
      POP('#qmark', MK.hook2[0] + 0.1, { s: 0.2, r: -30 });
      tl.to('#qmark', { rotation: 12, duration: 0.3, yoyo: true, repeat: 5, ease: 'sine.inOut' }, MK.hook2[0] + 0.7);
      OUT(['#f1', '#rack', '#qmark'], E.hook2 - 0.32);

      /* S2: iceberg */
      IN('#berg', B.real1 + 0.1, { y: 60 });
      tl.to('#berg', { y: -10, duration: 1.2, yoyo: true, repeat: 5, ease: 'sine.inOut' }, B.real1 + 0.6);
      POP('#harta-tag', MK.real1[0] + 0.1, { s: 0.4 });
      tl.to('#berg-low', { opacity: 1, duration: 0.8, ease: 'power2.out' }, B.real2 + 0.4);
      IN('#hidden-tag', MK.real2[0] + 0.1, { y: 14 });
      IN('#ch1', B.real3 + 0.3, { x: -60, y: 0 });
      IN('#ch2', B.real4 + 0.3, { x: -60, y: 0 });
      IN('#ch3', B.real5 + 0.3, { x: -60, y: 0 });
      tl.fromTo('#ch3 .ci svg', { rotation: -35 }, { rotation: 10, duration: 0.14, yoyo: true, repeat: 3, ease: 'power2.in', immediateRender: false }, MK.real5[0] + 0.15);
      OUT(['#berg', '#harta-tag', '#hidden-tag', '#ch1', '#ch2', '#ch3'], E.real5 - 0.32);

      /* family group: rain, then the Wasitah umbrella opens */
      HOLD('#g1-dad', 0.1, B.real6); HOLD('#g1-dadg', 1, B.real6);
      IN('#g1-frame', B.real6 + 0.1, { y: 50 });
      IN('#g1-cloud', B.real6 + 0.3, { y: -40 });
      const rain0 = B.real6 + 0.6, rainStop = B.brand1 + 0.6;
      tl.fromTo('#g1-rain', { opacity: 0 }, { opacity: 1, duration: 0.3 }, rain0);
      tl.fromTo('.g1-drop', { y: -40 }, { y: 140, duration: 0.55, ease: 'none', repeat: Math.max(1, Math.floor((rainStop - rain0) / 0.55)), stagger: 0.07 }, rain0);
      tl.to('#g1-rain', { opacity: 0, duration: 0.3 }, rainStop + 0.1);
      tl.fromTo('#g1-umb', { opacity: 0, scaleX: 0.08, scaleY: 0.5, transformOrigin: '50% 100%' },
        { opacity: 1, scaleX: 1, scaleY: 1, duration: 0.55, ease: 'back.out(1.6)' }, rainStop);
      tl.to('#g1-cloud', { x: 260, opacity: 0, duration: 0.8, ease: 'power2.in' }, rainStop + 0.2);
      SMILE('#g1-frame', rainStop + 0.6);
      tl.to(['#g1-umb', '#g1-frame'], { y: -70, duration: 0.5, ease: 'power2.inOut' }, B.brand2);
      IN(['#rt-a', '#rt-b', '#route'], B.brand2 + 0.2, { y: 16 });
      tl.fromTo('#rt-fill', { scaleX: 0 }, { scaleX: 1, duration: 1.2, ease: 'power1.inOut' }, B.brand2 + 0.5);
      tl.fromTo('#pin', { x: 0 }, { x: 444, duration: 1.2, ease: 'power1.inOut' }, B.brand2 + 0.5);
      POP('#flag', B.brand2 + 1.6, { s: 0.2 });
      OUT(['#g1-umb', '#g1-frame', '#route', '#rt-a', '#rt-b'], E.brand2 - 0.32);

      /* S4: calendar -> PELAN box -> maze */
      IN(['#cal', '#cal-lbl'], B.beza1 + 0.1, { y: 50 });
      DRAW('#calring', 260, MK.beza1[0] + 0.1, 0.6);
      POP('#cal-heart', MK.beza1[0] + 0.7, { s: 0.2 });
      OUT(['#cal', '#cal-lbl', '#cal-heart'], B.beza2 - 0.05, { y: -50 });
      IN(['#pbox', '#pbox-lbl'], B.beza2 + 0.1, { y: 60 });
      ['#it1', '#it2', '#it3'].forEach((s, i) => {
        POP(s, B.beza2 + 0.2 + i * 0.12, { s: 0.3 });
        tl.to(s, { y: 300, opacity: 0, duration: 0.42, ease: 'power2.in' }, B.beza2 + 0.5 + i * 0.3);
        tl.fromTo('#pbox', { scaleY: 1 }, { scaleY: 0.94, transformOrigin: '50% 100%', duration: 0.08, yoyo: true, repeat: 1, immediateRender: false }, B.beza2 + 0.9 + i * 0.3);
      });
      tl.to(['#flapL', '#flapR'], { scaleY: 0.12, svgOrigin: '170 70', duration: 0.3, ease: 'power2.in' }, B.beza2 + 1.65);
      POP('#pbox-ok', B.beza2 + 1.9, { s: 0.2 });
      OUT(['#pbox', '#pbox-lbl', '#pbox-ok'], B.beza3 - 0.05, { y: -50 });
      IN('#maze', B.beza3 + 0.1, { y: 40, s: 0.9 });
      POP(['#mq0', '#mq1', '#mq2', '#mq3'], B.beza3 + 0.3, { s: 0.3, st: 0.15 });
      tl.to(['#mq0', '#mq1', '#mq2', '#mq3'], { y: -12, duration: 0.35, yoyo: true, repeat: 3, ease: 'sine.inOut', stagger: 0.1 }, B.beza3 + 0.8);
      DRAW('#mazepath', 1100, B.beza3 + 0.9, 1.3);
      tl.to(['#mq0', '#mq1', '#mq2', '#mq3'], { opacity: 0, scale: 0.5, duration: 0.3, stagger: 0.1 }, B.beza3 + 1.6);
      POP('#maze-ok', B.beza3 + 2.2, { s: 0.2 });
      OUT(['#maze', '#maze-ok'], E.beza3 - 0.32);

      /* S5: six hexes */
      POP(['#hx0', '#hx1', '#hx2', '#hx3', '#hx4', '#hx5'], B.m0 + 0.3, { s: 0.2, r: -40, st: 0.12 });
      POP('#pakej', B.m0 + 1.5, { s: 0.4 });
      OUT(['#hx0', '#hx1', '#hx2', '#hx3', '#hx4', '#hx5', '#pakej'], E.m0 - 0.32);

      /* S6: benefits */
      ['m1', 'm2', 'm3', 'm4', 'm5'].forEach((k, i) => {
        tl.fromTo('#bn' + (i + 1), { opacity: 0 }, { opacity: 1, duration: 0.2 }, B[k]);
        tl.to('#bn' + (i + 1), { opacity: 0, duration: 0.25 }, E[k] - 0.27);
      });
      IN('#laptop', B.m1 + 0.1, { y: 50 });
      tl.fromTo('#laptop .sbar', { scaleY: 0.4, transformOrigin: '50% 50%' }, { scaleY: 1.4, duration: 0.18, yoyo: true, repeat: 15, stagger: 0.06, ease: 'sine.inOut' }, B.m1 + 0.7);
      POP('#bub', B.m1 + 0.6, { s: 0.3 });
      tl.to('#bub i', { y: -10, duration: 0.22, yoyo: true, repeat: 9, stagger: 0.1, ease: 'sine.inOut' }, B.m1 + 1.0);
      IN('#printer', B.m2 + 0.1, { y: -20 });
      tl.fromTo('#rc', { y: -400 }, { y: 0, duration: 1.0, ease: 'steps(8)' }, B.m2 + 0.3);
      tl.fromTo('#seal', { opacity: 0, scale: 2.2, rotation: -40 }, { opacity: 1, scale: 1, rotation: -12, duration: 0.25, ease: 'power4.in' }, B.m2 + 1.5);
      POP('#seal-lbl', B.m2 + 1.75, { s: 0.4 });
      IN('#rc-tag', B.m2 + 2.0, { y: 16 });
      IN(['#bat-lbl', '#battery', '#bat-pct'], B.m3 + 0.1, { y: 40 });
      tl.fromTo('#batfill', { scaleX: 0, transformOrigin: '0% 50%' }, { scaleX: 1, duration: 1.4, ease: 'power1.inOut' }, B.m3 + 0.4);
      COUNT('#bat-pct', 0, 100, B.m3 + 0.4, 1.4, (v) => Math.round(v) + '%');
      tl.to('#battery', { scale: 1.05, duration: 0.2, yoyo: true, repeat: 1 }, B.m3 + 1.85);
      POP('#bat-tag', B.m3 + 1.9, { s: 0.4 });
      IN('#flock', B.m4 + 0.1, { x: -60, y: 0 });
      IN('#phone', B.m4 + 0.25, { x: 60, y: 0 });
      tl.fromTo('#fly', { opacity: 0, x: 0, y: 0, scale: 1 }, { opacity: 1, duration: 0.15 }, B.m4 + 0.9);
      tl.to('#fly', { x: 340, y: -40, scale: 0.6, duration: 0.7, ease: 'power2.inOut' }, B.m4 + 1.0);
      tl.to('#fly', { opacity: 0, duration: 0.12 }, B.m4 + 1.65);
      POP('#notif', B.m4 + 1.6, { s: 0.5 });
      IN(['#dw1', '#dw2'], B.m5 + 0.1, { y: 50, st: 0.15 });
      DRAW('#dw1 .sig', 260, B.m5 + 0.6, 0.6);
      DRAW('#dw2 .sig', 260, B.m5 + 1.2, 0.6);
      tl.fromTo(['#ptag', '#ptag-t'], { opacity: 0, y: -220 }, { opacity: 1, y: 0, duration: 0.7, ease: 'bounce.out' }, B.m5 + 1.7);
      tl.to(['#ptag', '#ptag-t'], { rotation: 6, transformOrigin: '15% 50%', duration: 0.4, yoyo: true, repeat: 3, ease: 'sine.inOut' }, B.m5 + 2.4);
      POP('#free', B.m5 + 2.2, { s: 0.4 });
      IN('#free-note', B.m5 + 2.5, { y: 12 });

      /* S7: badges around the emblem */
      POP('#emb', B.sum1 + 0.2, { s: 0.3 });
      for (let i = 0; i < 6; i++) {
        const t0 = B.sum1 + 0.5 + i * 0.4;
        tl.fromTo('#sp' + i, { opacity: 0 }, { opacity: 0.9, duration: 0.25 }, t0);
        POP('#bd' + i, t0 + 0.1, { s: 0.3 });
        IN('#bl' + i, t0 + 0.2, { y: 10 });
      }
      tl.to('#emb', { scale: 1.08, duration: 0.25, yoyo: true, repeat: 1, ease: 'power1.inOut' }, B.sum1 + 3.0);
      OUT(['#emb', '#bd0', '#bd1', '#bd2', '#bd3', '#bd4', '#bd5', '#bl0', '#bl1', '#bl2', '#bl3', '#bl4', '#bl5', '#sp0', '#sp1', '#sp2', '#sp3', '#sp4', '#sp5'], E.sum1 - 0.32);

      /* S8: balance, then frozen house */
      const BEAM = (deg, t, d = 0.6) => {
        tl.to('#beam', { rotation: deg, svgOrigin: '280 63', duration: d, ease: 'back.out(1.8)' }, t);
        tl.to('#panL', { rotation: -deg, svgOrigin: '80 64', duration: d, ease: 'back.out(1.8)' }, t);
        tl.to('#panR', { rotation: -deg, svgOrigin: '480 64', duration: d, ease: 'back.out(1.8)' }, t);
      };
      IN('#scale', B.why1 + 0.1, { y: 50 });
      BEAM(9, B.why1 + 0.4);
      IN(['#sc-l', '#sc-r'], B.why1 + 0.6, { y: 14 });
      tl.fromTo('#w-doc', { opacity: 0, y: -120 }, { opacity: 1, y: 0, duration: 0.35, ease: 'power2.in' }, B.why2 + 0.1);
      BEAM(-4, B.why2 + 0.45);
      tl.fromTo('#w-coin', { opacity: 0, y: -120 }, { opacity: 1, y: 0, duration: 0.35, ease: 'power2.in' }, B.why2 + 0.6);
      BEAM(0, B.why2 + 1.06, 0.8);
      POP('#sc-ok', B.why2 + 1.5, { s: 0.2 });
      OUT(['#scale', '#sc-l', '#sc-r', '#sc-ok'], B.why3 - 0.05, { y: -50 });
      IN('#house', B.why3 + 0.1, { y: 40 });
      tl.fromTo('#ice', { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.4, ease: 'back.out(1.6)' }, B.why3 + 0.3);
      POP('#beku', MK.why3[0] + 0.1, { s: 0.4 });
      tl.to('#cracks', { opacity: 1, duration: 0.15 }, B.why3 + 1.0);
      tl.fromTo('#ice', { x: 0 }, { x: 8, duration: 0.05, yoyo: true, repeat: 5, ease: 'none', immediateRender: false }, B.why3 + 1.0);
      tl.to('#ice', { opacity: 0, scale: 1.18, duration: 0.5, ease: 'power2.out' }, B.why3 + 1.3);
      tl.to('#beku', { opacity: 0, duration: 0.2 }, B.why3 + 1.4);
      POP('#lega', B.why3 + 1.6, { s: 0.4 });
      POP(['#spk0', '#spk1', '#spk2'], B.why3 + 1.6, { s: 0.2, r: 90, st: 0.1 });
      tl.to('#house', { y: -18, duration: 0.18, yoyo: true, repeat: 3, ease: 'power2.out' }, B.why3 + 1.7);
      OUT(['#house', '#lega', '#spk0', '#spk1', '#spk2'], E.why3 - 0.32);

      /* S9: ticket price, 180-month ring, 180-dot grid */
      tl.fromTo(['#ticket', '#tk-from', '#tk-price'], { opacity: 0, y: 50, rotation: -3 }, { opacity: 1, y: 0, rotation: 0, duration: 0.5, ease: 'back.out(1.6)' }, B.price1 + 0.1);
      COUNT('#tk-price', 0, 32.40, B.price1 + 0.5, 1.1, (v) => 'RM' + v.toFixed(2));
      IN('#tk-unit', B.price1 + 1.2, { y: 10 });
      IN('#perday', B.price1 + 1.7, { y: 10 });
      POP(['#donut', '#dn-t'], B.price2 + 0.1, { s: 0.4 });
      DRAW('#donutc', 604, B.price2 + 0.4, 1.2);
      COUNT('#dn-t b', 0, 180, B.price2 + 0.4, 1.2, (v) => String(Math.round(v)));
      POP('#dn-tag', B.price2 + 1.6, { s: 0.4 });
      OUT(['#ticket', '#tk-from', '#tk-price', '#tk-unit', '#perday', '#donut', '#dn-t', '#dn-tag'], B.price3 - 0.05, { y: -40 });
      IN('#dgrid', B.price3 + 0.1, { y: 30 });
      const dots = $$('#dgrid i');
      tl.to(dots.slice(0, 54), { backgroundColor: GOLD, duration: 0.12, stagger: 0.018 }, B.price3 + 0.4);
      IN(['#lg1', '#lg2'], B.price3 + 0.5, { y: 10 });
      tl.to(dots.slice(54), { backgroundColor: GREEN, duration: 0.12, stagger: 0.006 }, B.price3 + 2.2);
      POP('#gr-tag', B.price3 + 3.0, { s: 0.5 });
      OUT(['#dgrid', '#lg1', '#lg2', '#gr-tag'], E.price3 - 0.32);
      HOLD(['#g2-cloud', '#g2-rain'], 0, B.price4);
      HOLD('#g2-dad', 0.1, B.price4); HOLD('#g2-dadg', 1, B.price4);
      IN('#g2-frame', B.price4 + 0.1, { y: 50 });
      tl.fromTo('#g2-umb', { opacity: 0, scaleX: 0.08, scaleY: 0.5, transformOrigin: '50% 100%' },
        { opacity: 1, scaleX: 1, scaleY: 1, duration: 0.55, ease: 'back.out(1.6)' }, B.price4 + 0.5);
      SMILE('#g2-frame', B.price4 + 0.9);
      tl.to('#g2-umb', { rotation: 3, transformOrigin: '50% 100%', duration: 0.6, yoyo: true, repeat: 2, ease: 'sine.inOut' }, B.price4 + 1.1);
      OUT(['#g2-umb', '#g2-frame'], E.price4 - 0.32);

      /* S10: toggle, then end card */
      IN('#toggle', B.cta1 + 0.1, { y: 30 });
      const tClick = B.cta1 + 2.5;
      tl.fromTo('#cursor', { opacity: 0, x: 60, y: 60 }, { opacity: 1, x: 0, y: 0, duration: 0.3 }, tClick - 1.0);
      tl.to('#cursor', { x: 295 - 640, y: 785 - 1100, duration: 0.6, ease: 'power2.inOut' }, tClick - 0.65);
      tl.to('#cursor', { scale: 0.82, duration: 0.08, yoyo: true, repeat: 1 }, tClick);
      tl.fromTo('#ripple', { opacity: 0.9, scale: 0.3, x: 250, y: 740 }, { opacity: 0, scale: 1.7, x: 250, y: 740, duration: 0.5, ease: 'power2.out', immediateRender: false }, tClick);
      tl.to('#knob', { x: 370, duration: 0.35, ease: 'back.out(1.6)' }, tClick + 0.05);
      tl.to('#toggle', { backgroundColor: GREEN, duration: 0.3 }, tClick + 0.05);
      tl.to('.tg-l', { opacity: 0, duration: 0.15 }, tClick + 0.05);
      tl.to('.tg-r', { opacity: 1, duration: 0.25 }, tClick + 0.2);
      tl.to('#cursor', { x: 120, y: -100, opacity: 0, duration: 0.5, ease: 'power2.in' }, tClick + 0.5);
      OUT('#toggle', B.cta2 - 0.05);
      tl.fromTo('#end-umb', { opacity: 0, scaleX: 0.08, scaleY: 0.5, transformOrigin: '50% 100%' },
        { opacity: 1, scaleX: 1, scaleY: 1, duration: 0.6, ease: 'back.out(1.6)' }, B.cta2 + 0.3);
      IN('#end-wm', B.cta2 + 0.9, { y: 0, s: 1.25, d: 0.4, e: 'power4.out' });
      IN('#end-sub', B.cta2 + 1.15, { y: 16 });
      tl.fromTo('#end-line', { scaleX: 0 }, { scaleX: 1, duration: 0.5, ease: 'power2.out' }, B.cta2 + 1.35);
      IN('#end-co', B.cta2 + 1.5, { y: 16 });
      tl.to('#end-umb', { rotation: 3, transformOrigin: '50% 100%', duration: 0.8, yoyo: true, repeat: 3, ease: 'sine.inOut' }, B.cta2 + 1.4);

      window.__timelines["main"] = tl;
