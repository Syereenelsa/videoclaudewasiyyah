      const tl = gsap.timeline({ paused: true });
      const $ = (s) => document.querySelector(s);
      const $$ = (s) => Array.from(document.querySelectorAll(s));
      // time a word of a caption appears
      const wt = (k, i) => B[k] + 0.15 + i * WG;

      const IN = (s, t, o = {}) => tl.fromTo(s, { opacity: 0, x: o.x ?? 0, y: o.y ?? 40, scale: o.s ?? 0.96 },
        { opacity: 1, x: 0, y: 0, scale: 1, duration: o.d ?? 0.45, ease: o.e ?? 'power3.out', stagger: o.st ?? 0 }, t);
      const POP = (s, t, o = {}) => tl.fromTo(s, { opacity: 0, scale: o.s ?? 0.3, rotation: o.r ?? 0 },
        { opacity: 1, scale: 1, rotation: 0, duration: o.d ?? 0.5, ease: o.e ?? 'back.out(2.4)', stagger: o.st ?? 0, transformOrigin: o.o ?? '50% 50%' }, t);
      const DROP = (s, t, o = {}) => tl.fromTo(s, { opacity: 0, y: o.from ?? -320 },
        { opacity: 1, y: 0, duration: o.d ?? 0.8, ease: 'bounce.out', stagger: o.st ?? 0 }, t);
      const STAMP = (s, t) => tl.fromTo(s, { opacity: 0, scale: 2.4 }, { opacity: 1, scale: 1, duration: 0.22, ease: 'power4.in' }, t);
      const OUT = (s, t, o = {}) => tl.to(s, { opacity: 0, y: o.y ?? -30, x: o.x ?? 0, scale: o.s ?? 0.94, duration: o.d ?? 0.3, ease: 'power2.in', stagger: o.st ?? 0 }, t);
      const SHAKE = (s, t) => tl.fromTo(s, { x: 0 }, { x: 10, duration: 0.05, yoyo: true, repeat: 5, ease: 'none', immediateRender: false }, t);
      const HOP = (s, t, o = {}) => tl.to(s, { y: o.y ?? -22, duration: 0.18, yoyo: true, repeat: o.n ?? 1, ease: 'power2.out', stagger: o.st ?? 0.08 }, t);
      const SMILE = (root, t) => { tl.to(root + ' .m-sad', { opacity: 0, duration: 0.15 }, t); tl.to(root + ' .m-happy', { opacity: 1, duration: 0.15 }, t); };
      const WAVE = (s, t, n, origin) => tl.fromTo(s, { rotation: -8, svgOrigin: origin }, { rotation: 18, svgOrigin: origin, duration: 0.32, yoyo: true, repeat: n, ease: 'sine.inOut' }, t);
      const BOB = (s, t, dur) => tl.fromTo(s, { y: 0 }, { y: -10, duration: 0.7, yoyo: true, repeat: Math.max(1, Math.floor(dur / 0.7) - 1), ease: 'sine.inOut', immediateRender: false }, t);

      /* background drift */
      tl.fromTo('#dots', { x: 0, y: 0 }, { x: -44, y: -88, duration: DUR, ease: 'none' }, 0);

      /* captions: words appear one by one; highlighted words get a pulse */
      Object.keys(B).forEach((k) => {
        const cap = '#cap-' + k;
        const words = $$(cap + ' .w');
        if (k !== 'hook1') {
          tl.fromTo(cap, { opacity: 0 }, { opacity: 1, duration: 0.01 }, B[k]);
          tl.fromTo(words, { opacity: 0, y: 22, scale: 0.85 }, { opacity: 1, y: 0, scale: 1, duration: 0.32, ease: 'back.out(2)', stagger: WG }, B[k] + 0.15);
        }
        words.forEach((w, i) => {
          if (w.querySelector('.hg, .hr, .hgr')) {
            tl.to(w, { scale: 1.12, duration: 0.16, yoyo: true, repeat: 1, ease: 'power1.inOut' }, (k === 'hook1' ? 0.4 : wt(k, i)) + 0.32);
          }
        });
        tl.to(cap, { opacity: 0, y: -12, duration: 0.2, ease: 'power2.in' }, E[k] - 0.22);
      });

      /* section chips */
      TAGKEYS.forEach((k, i) => {
        const end = i + 1 < TAGKEYS.length ? B[TAGKEYS[i + 1]] : DUR;
        if (k !== 'hook1') POP('#tag-' + k, B[k], { s: 0.6, d: 0.4 });
        tl.to('#tag-' + k, { opacity: 0, duration: 0.18 }, end - 0.2);
      });

      /* S1 hook: calendar and question already on screen at frame 0 */
      BOB('#cal', 0, E.hook1);
      tl.fromTo('#qb', { rotation: -10 }, { rotation: 10, duration: 0.4, yoyo: true, repeat: 5, ease: 'sine.inOut', immediateRender: false }, 0);
      OUT(['#cal', '#qb'], B.hook2 - 0.05, { y: -40 });
      POP('#cl-t2', B.hook2 + 0.05, { s: 0 }); POP('#cl-t1', B.hook2 + 0.15, { s: 0 });
      POP('#cloud', B.hook2 + 0.2, { s: 0.2, o: '50% 100%' });
      IN('#h-atuk', B.hook2, { y: 70 });
      POP('#h-house', wt('hook2', 1), { s: 0.2 });
      POP('#h-car', wt('hook2', 3), { s: 0.2 });
      POP('#h-cash', wt('hook2', 4) + 0.1, { s: 0.2, r: -20 });
      POP(['#h-sp0', '#h-sp1', '#h-sp2'], wt('hook2', 5), { st: 0.12, r: 90 });
      tl.to(['#h-sp0', '#h-sp1', '#h-sp2'], { rotation: 45, scale: 0.8, duration: 0.5, yoyo: true, repeat: 2, ease: 'sine.inOut' }, wt('hook2', 5) + 0.6);
      tl.to('#h-car', { x: 16, duration: 0.5, yoyo: true, repeat: 2, ease: 'sine.inOut' }, wt('hook2', 3) + 0.5);
      OUT(['#cloud', '#cl-t1', '#cl-t2', '#h-house', '#h-car', '#h-cash', '#h-sp0', '#h-sp1', '#h-sp2', '#h-atuk'], E.hook2 - 0.32);

      /* S2 realiti */
      DROP('#folder', B.real1 + 0.2);
      STAMP('#st-bm', wt('real2', 1) + 0.18);
      SHAKE('#folder', wt('real2', 1) + 0.4);
      OUT(['#folder', '#st-bm'], B.real3 - 0.05, { y: -60 });
      POP('#rc1', wt('real3', 0) + 0.1, { s: 0.4 });
      POP('#rc2', B.real4 + 0.15, { s: 0.4 });
      tl.fromTo('#rc2 .art', { rotation: 0 }, { rotation: 9, duration: 0.07, yoyo: true, repeat: 7, ease: 'none', immediateRender: false }, B.real4 + 0.6);
      POP('#rc3', wt('real5', 3), { s: 0.4 });
      tl.to(['#rc1', '#rc2', '#rc3'], { y: -24, scale: 0.84, opacity: 0.55, duration: 0.5, ease: 'power2.inOut' }, B.real6);
      IN(['#f1-mom', '#f1-girl', '#f1-boy'], B.real6 + 0.2, { y: 80, st: 0.12 });
      ['#tear1', '#tear2', '#tear3'].forEach((s, i) => {
        tl.fromTo(s, { opacity: 0, y: 0 }, { opacity: 1, y: 30, duration: 0.25, ease: 'none' }, B.real6 + 1.0 + i * 0.25);
        tl.to(s, { opacity: 0, y: 70, duration: 0.45, ease: 'power1.in' }, B.real6 + 1.25 + i * 0.25);
      });
      OUT(['#rc1', '#rc2', '#rc3'], E.real6 - 0.32);

      /* S3 brand (family stays from S2) */
      POP('#bcard', B.brand1 + 0.25, { s: 0.3 });
      POP(['#b-sp0', '#b-sp1', '#b-sp2'], B.brand1 + 0.55, { st: 0.12, r: 90 });
      SMILE('#fam1', B.brand1 + 0.9);
      HOP(['#f1-mom', '#f1-girl', '#f1-boy'], B.brand1 + 0.95);
      POP(['#heart1', '#heart2'], B.brand1 + 1.1, { st: 0.2 });
      tl.to(['#heart1', '#heart2'], { y: -40, opacity: 0, duration: 1.2, ease: 'power1.in', stagger: 0.2 }, B.brand1 + 1.8);
      IN('#track', B.brand2, { y: 20 });
      tl.fromTo('#tr-fill', { scaleX: 0 }, { scaleX: 1, duration: 1.0, ease: 'power1.inOut' }, B.brand2 + 0.3);
      POP('#tr-end', B.brand2 + 1.3, { s: 0.2 });
      HOP(['#f1-mom', '#f1-girl', '#f1-boy'], B.brand2 + 1.4);
      OUT(['#bcard', '#track', '#b-sp0', '#b-sp1', '#b-sp2', '#f1-mom', '#f1-girl', '#f1-boy'], E.brand2 - 0.32);

      /* S4 bezanya */
      POP('#clock', B.beza1 + 0.1, { s: 0.3 });
      tl.fromTo('#ck-m', { rotation: 0, svgOrigin: '80 84' }, { rotation: 720, svgOrigin: '80 84', duration: 2.2, ease: 'power1.inOut' }, B.beza1 + 0.3);
      tl.fromTo('#ck-h', { rotation: 0, svgOrigin: '80 84' }, { rotation: 60, svgOrigin: '80 84', duration: 2.2, ease: 'power1.inOut' }, B.beza1 + 0.3);
      IN('#b-atuk', B.beza1 + 0.2, { y: 70 });
      POP('#ck-heart', wt('beza1', 5), { s: 0.2 });
      WAVE('#b-atuk .arm', B.beza1 + 0.7, 5, '78 106');
      OUT(['#clock', '#ck-heart', '#b-atuk'], B.beza2 - 0.05, { x: -80, y: 0 });
      IN('#cardA', B.beza2 + 0.1, { y: 50 });
      POP('#cardA-r0', wt('beza2', 0) + 0.2, { s: 0.5 });
      POP('#cardA-r1', wt('beza2', 1) + 0.2, { s: 0.5 });
      POP('#cardA-r2', wt('beza2', 3) + 0.2, { s: 0.5 });
      IN('#cardB', B.beza3 + 0.1, { y: 50 });
      POP(['#cardB-r0', '#cardB-r1', '#cardB-r2'], B.beza3 + 0.4, { s: 0.5, st: 0.22 });
      POP('#bigx', wt('beza3', 3) + 0.2, { s: 2.2, e: 'power4.in', d: 0.25 });
      tl.to('#cardB', { opacity: 0.55, duration: 0.3 }, wt('beza3', 3) + 0.45);
      tl.to('#cardA', { scale: 1.05, duration: 0.22, yoyo: true, repeat: 1, ease: 'power1.inOut' }, wt('beza3', 3) + 0.6);
      OUT(['#cardA', '#cardB', '#bigx'], E.beza3 - 0.32);

      /* S5 six benefits */
      POP('#m-six', B.m0 + 0.1, { s: 0.2 });
      (() => { const el = $('#m-six'); const o = { v: 1 };
        tl.to(o, { v: 6, duration: 0.8, ease: 'power1.out', onUpdate: () => { el.textContent = String(Math.round(o.v)); } }, B.m0 + 0.15); })();
      POP(['#m-sl0', '#m-sl1', '#m-sl2', '#m-sl3', '#m-sl4', '#m-sl5'], B.m0 + 0.6, { st: 0.15, s: 0.2 });
      POP('#m-pk', wt('m0', 4), { s: 0.4 });
      OUT(['#m-six', '#m-sl0', '#m-sl1', '#m-sl2', '#m-sl3', '#m-sl4', '#m-sl5', '#m-pk'], E.m0 - 0.32);

      /* S6 benefit groups */
      ['m1', 'm2', 'm3', 'm4', 'm5'].forEach((k, i) => {
        tl.fromTo('#bn' + (i + 1), { opacity: 0 }, { opacity: 1, duration: 0.2 }, B[k]);
        tl.to('#bn' + (i + 1), { opacity: 0, duration: 0.25 }, E[k] - 0.27);
      });
      // m1 penerangan
      POP('#board', B.m1 + 0.1, { s: 0.4 });
      tl.fromTo('#board .bl', { scaleX: 0, transformOrigin: '0% 50%' }, { scaleX: 1, duration: 0.35, stagger: 0.3, ease: 'power2.out' }, B.m1 + 0.6);
      POP('#b1-ck', B.m1 + 1.7, { s: 0.2 });
      IN(['#aud1', '#aud2', '#aud3'], wt('m1', 4), { y: 50, st: 0.12 });
      HOP(['#aud1', '#aud2', '#aud3'], wt('m1', 4) + 1.0, { y: -14, n: 3, st: 0.1 });
      // m2 khairiat kematian
      IN('#weight', B.m2 + 0.1, { y: 50 });
      DROP('#env', wt('m2', 2), { from: -260, d: 0.6 });
      tl.to('#weight', { scaleY: 0.62, scaleX: 0.8, transformOrigin: '50% 100%', duration: 0.5, ease: 'back.out(1.6)' }, wt('m2', 3) + 0.35);
      tl.to('#env', { y: 80, duration: 0.5, ease: 'back.out(1.6)' }, wt('m2', 3) + 0.35);
      IN('#w-arrow', wt('m2', 3) + 0.6, { y: -20 });
      POP('#w-tag', wt('m2', 3) + 0.8, { s: 0.4 });
      // m3 peruntukan pusaka
      IN('#jar', B.m3 + 0.1, { y: 50 });
      ['#coin1', '#coin2', '#coin3'].forEach((s, i) => {
        const t0 = wt('m3', 2) + i * 0.4;
        tl.fromTo(s, { opacity: 0, y: -80 }, { opacity: 1, y: 120, duration: 0.4, ease: 'power2.in' }, t0);
        tl.to(s, { opacity: 0, duration: 0.08 }, t0 + 0.4);
        tl.fromTo('#jar', { scaleY: 1 }, { scaleY: 0.93, transformOrigin: '50% 100%', duration: 0.08, yoyo: true, repeat: 1, immediateRender: false }, t0 + 0.4);
      });
      POP('#j-tag', wt('m3', 2) + 1.4, { s: 0.4 });
      IN('#wallet', B.m3 + 0.4, { x: 40, y: 0 });
      POP('#nolock', wt('m3', 5), { s: 0.2 });
      IN('#wl-tag', wt('m3', 5) + 0.3, { y: 14 });
      // m4 bilik kebal
      IN('#vault', B.m4 + 0.1, { y: 50 });
      tl.fromTo('#dial', { rotation: 0, svgOrigin: '104 106' }, { rotation: 300, svgOrigin: '104 106', duration: 1.1, ease: 'power2.inOut' }, B.m4 + 0.4);
      IN('#v-arrow', wt('m4', 5), { x: -20, y: 0 });
      IN('#salinan', wt('m4', 6), { x: -120, y: 0, s: 0.6 });
      POP('#v-tag', wt('m4', 7) + 0.2, { s: 0.4 });
      // m5 wasi & wasiat
      DROP('#dwasi', wt('m5', 0), { from: -260, d: 0.7 });
      DROP('#dwasiat', wt('m5', 3), { from: -260, d: 0.7 });
      STAMP('#st-free', wt('m5', 5) + 0.3);
      SHAKE(['#dwasi', '#dwasiat'], wt('m5', 5) + 0.52);
      IN('#free-note', wt('m5', 5) + 0.7, { y: 14 });

      /* S7 summary checklist */
      IN('#sumcard', B.sum1 + 0.1, { y: 60 });
      for (let i = 0; i < 6; i++) {
        const t0 = B.sum1 + 0.7 + i * 0.5;
        IN('#sr' + i, t0, { x: -40, y: 0, d: 0.35 });
        tl.to('#sc' + i, { backgroundColor: '#2E9E73', borderColor: '#2E9E73', duration: 0.15 }, t0 + 0.3);
        tl.fromTo('#sc' + i + ' svg', { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.3, ease: 'back.out(3)' }, t0 + 0.3);
      }
      tl.to('#sumcard', { scale: 1.03, duration: 0.25, yoyo: true, repeat: 1, ease: 'power1.inOut' }, B.sum1 + 4.0);
      OUT('#sumcard', E.sum1 - 0.32);

      /* S8 kenapa */
      POP('#w-shield', B.why1 + 0.2, { s: 0.2 });
      IN('#w-doc', wt('why2', 0), { x: -90, y: 0 });
      IN('#w-coins', wt('why2', 2), { x: 90, y: 0 });
      tl.to('#w-shield', { scale: 1.1, duration: 0.2, yoyo: true, repeat: 1 }, wt('why2', 2) + 0.4);
      POP('#w-tag2', wt('why2', 2) + 0.7, { s: 0.4 });
      OUT(['#w-shield', '#w-doc', '#w-coins', '#w-tag2'], B.why3 - 0.05);
      IN('#house2', B.why3 + 0.1, { y: 40 });
      tl.fromTo('#ice', { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.35, ease: 'power2.out' }, wt('why3', 2));
      POP('#beku', wt('why3', 2) + 0.2, { s: 0.4 });
      POP('#lock', wt('why3', 2) + 0.35, { s: 0.3 });
      tl.to('#ice', { opacity: 0, scale: 1.06, duration: 0.8, ease: 'power1.in' }, wt('why3', 4) + 0.2);
      OUT('#beku', wt('why3', 4) + 0.3);
      tl.to('#shackle', { y: -16, duration: 0.3, ease: 'back.out(3)' }, wt('why3', 4) + 0.5);
      POP('#selamat', wt('why3', 4) + 0.6, { s: 0.4 });
      OUT(['#house2', '#lock', '#selamat'], E.why3 - 0.32);

      /* S9 harga */
      IN('#p-from', B.price1 + 0.1, { y: 14 });
      POP('#odo', B.price1 + 0.2, { s: 0.6 });
      $$('#odo .strip').forEach((el, i) => {
        const d = Number(el.dataset.digit);
        tl.fromTo(el, { y: 0 }, { y: -96 * (d === 0 ? 10 : d), duration: 1.0 + i * 0.18, ease: 'power3.out' }, wt('price1', 2) - 0.1);
      });
      POP('#p-bln', wt('price1', 3) + 0.4, { s: 0.4 });
      POP('#cal180', B.price2 + 0.2, { s: 0.3 });
      POP('#p-15', wt('price2', 3) + 0.3, { s: 0.4 });
      OUT(['#p-from', '#odo', '#p-bln', '#cal180', '#p-15'], B.price3 - 0.05);
      IN('#paybar', B.price3 + 0.1, { y: 30 });
      tl.fromTo('#pb-fill', { scaleX: 0 }, { scaleX: 1, duration: 0.7, ease: 'power2.out' }, B.price3 + 0.35);
      IN(['#f2-mom', '#f2-girl', '#f2-boy'], B.price3 + 0.2, { y: 80, st: 0.12 });
      POP('#pb-x', wt('price3', 4), { s: 2.2, e: 'power4.in', d: 0.25 });
      STAMP('#st-tp', wt('price3', 5) + 0.15);
      OUT(['#pb-x', '#st-tp'], B.price4 - 0.05, { y: 0 });
      POP('#p-shield', B.price4 + 0.2, { s: 0.2 });
      SMILE('#s9', B.price4 + 0.5);
      HOP(['#f2-mom', '#f2-girl', '#f2-boy'], B.price4 + 0.55, { n: 3 });
      OUT(['#paybar', '#p-shield', '#f2-mom', '#f2-girl', '#f2-boy'], E.price4 - 0.32);

      /* S10 mulakan */
      IN('#toggle', B.cta1 + 0.1, { y: 30 });
      const tClick = wt('cta1', 5) + 0.45;
      tl.fromTo('#cursor', { opacity: 0, x: 60, y: 60 }, { opacity: 1, x: 0, y: 0, duration: 0.3 }, tClick - 1.0);
      tl.to('#cursor', { x: 295 - 640, y: 765 - 1100, duration: 0.6, ease: 'power2.inOut' }, tClick - 0.65);
      tl.to('#cursor', { scale: 0.82, duration: 0.08, yoyo: true, repeat: 1 }, tClick);
      tl.fromTo('#ripple', { opacity: 0.9, scale: 0.3, x: 250, y: 720 }, { opacity: 0, scale: 1.7, x: 250, y: 720, duration: 0.5, ease: 'power2.out', immediateRender: false }, tClick);
      tl.to('#knob', { x: 370, duration: 0.35, ease: 'back.out(1.6)' }, tClick + 0.05);
      tl.to('#toggle', { backgroundColor: '#2E9E73', duration: 0.3 }, tClick + 0.05);
      tl.to('.tg-l', { opacity: 0, duration: 0.15 }, tClick + 0.05);
      tl.to('.tg-r', { opacity: 1, duration: 0.25 }, tClick + 0.2);
      tl.to('#cursor', { x: 120 - 640 + 300, y: 1000 - 1100, opacity: 0, duration: 0.5, ease: 'power2.in' }, tClick + 0.5);
      OUT('#toggle', B.cta2 - 0.05);
      POP('#bcard2', B.cta2 + 0.2, { s: 0.3 });
      POP(['#c-sp0', '#c-sp1'], B.cta2 + 0.5, { st: 0.12, r: 90 });
      IN('#host', B.cta2 + 0.3, { y: 80 });
      WAVE('#host .arm', B.cta2 + 0.8, 7, '78 106');
      OUT(['#bcard2', '#c-sp0', '#c-sp1'], B.cta3 - 0.05, { y: -40 });
      IN('#btn-save', B.cta3 + 0.1, { y: 40 });
      IN('#btn-follow', B.cta3 + 0.25, { y: 40 });
      const c1 = wt('cta3', 0) + 0.5, c2 = wt('cta3', 2) + 0.7;
      tl.fromTo('#cursor2', { opacity: 0, x: 60, y: 60 }, { opacity: 1, x: 0, y: 0, duration: 0.3 }, c1 - 0.9);
      tl.to('#cursor2', { x: 706 - 640, y: 720 - 1100, duration: 0.55, ease: 'power2.inOut' }, c1 - 0.6);
      tl.to('#cursor2', { scale: 0.82, duration: 0.08, yoyo: true, repeat: 1 }, c1);
      tl.fromTo('#ripple2', { opacity: 0.9, scale: 0.3, x: 661, y: 675 }, { opacity: 0, scale: 1.7, x: 661, y: 675, duration: 0.5, ease: 'power2.out', immediateRender: false }, c1);
      tl.to('#bk-save', { backgroundColor: '#17325E', borderColor: '#17325E', duration: 0.15 }, c1 + 0.05);
      tl.fromTo('#bk-save svg', { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.3, ease: 'back.out(3)' }, c1 + 0.05);
      tl.to('#btn-save', { borderColor: '#17325E', duration: 0.2 }, c1 + 0.05);
      tl.to('#cursor2', { y: 870 - 1100, duration: 0.45, ease: 'power2.inOut' }, c2 - 0.5);
      tl.to('#cursor2', { scale: 0.82, duration: 0.08, yoyo: true, repeat: 1 }, c2);
      tl.fromTo('#ripple3', { opacity: 0.9, scale: 0.3, x: 661, y: 825 }, { opacity: 0, scale: 1.7, x: 661, y: 825, duration: 0.5, ease: 'power2.out', immediateRender: false }, c2);
      tl.to('#bk-follow', { backgroundColor: '#17325E', borderColor: '#17325E', duration: 0.15 }, c2 + 0.05);
      tl.fromTo('#bk-follow svg', { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.3, ease: 'back.out(3)' }, c2 + 0.05);
      tl.to('#btn-follow', { borderColor: '#17325E', duration: 0.2 }, c2 + 0.05);
      tl.to('#cursor2', { x: 760 - 640, y: 1000 - 1100, opacity: 0, duration: 0.5, ease: 'power2.in' }, c2 + 0.6);
      tl.to(['#btn-save', '#btn-follow'], { scale: 1.04, duration: 0.2, yoyo: true, repeat: 1, stagger: 0.15 }, c2 + 0.7);
      tl.to(['#btn-save', '#btn-follow', '#host'], { opacity: 0, duration: 0.5, ease: 'power1.in' }, DUR - 0.55);

      window.__timelines["main"] = tl;
