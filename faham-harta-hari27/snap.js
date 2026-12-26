// Usage: node snap.js out_dir t1 t2 ...  -> PNG stills for review
const {chromium} = require('playwright');
const path = require('path');
(async () => {
  const [out, ...ts] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({viewport:{width:1080,height:1920}});
  const errs=[]; p.on('pageerror', e=>errs.push(e.message)); p.on('console', m=>{if(m.type()==='error')errs.push(m.text())});
  await p.goto('file://' + path.resolve(__dirname, 'index.html') + '?render');
  await p.evaluate(() => window.ready);
  for (const t of ts) {
    await p.evaluate(t => window.seek(t), parseFloat(t));
    await p.screenshot({path: `${out}/t${String(t).padStart(5,'0')}.png`});
  }
  if (errs.length) console.log('ERRORS', errs);
  await b.close();
})();
