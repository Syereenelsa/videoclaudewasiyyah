// Render index.html to video frames -> MP4 (silent). Usage: node render.js [fps] [workers]
// Splits the timeline across parallel browser pages, each piping JPEG frames into its own ffmpeg.
const {chromium} = require('playwright');
const {spawn, execFileSync} = require('child_process');
const path = require('path'), fs = require('fs');
const FPS = +(process.argv[2] || 30), W = +(process.argv[3] || 4);
const OUT = path.resolve(__dirname, 'renders'); fs.mkdirSync(OUT, {recursive:true});

async function chunk(browser, k, from, to) {
  const page = await browser.newPage({viewport:{width:1080, height:1920}});
  await page.goto('file://' + path.resolve(__dirname, 'index.html') + '?render');
  await page.evaluate(() => window.ready);
  const file = path.join(OUT, `part${k}.mp4`);
  const ff = spawn('ffmpeg', ['-v','error','-y','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-',
    '-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-r',String(FPS), file], {stdio:['pipe','inherit','inherit']});
  for (let f = from; f < to; f++) {
    await page.evaluate(t => window.seek(t), f / FPS);
    const buf = await page.screenshot({type:'jpeg', quality:95});
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (k === 0 && f % 60 === 0) console.log(`frame ${f}/${to}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await page.close();
  return file;
}

(async () => {
  const browser = await chromium.launch();
  const probe = await browser.newPage(); await probe.goto('file://' + path.resolve(__dirname, 'index.html') + '?render');
  const dur = await probe.evaluate(() => window.DUR); await probe.close();
  const total = Math.round(dur * FPS), per = Math.ceil(total / W);
  const files = await Promise.all([...Array(W)].map((_, k) => chunk(browser, k, k*per, Math.min(total, (k+1)*per))));
  await browser.close();
  const list = path.join(OUT, 'parts.txt');
  fs.writeFileSync(list, files.map(f => `file '${f}'`).join('\n'));
  execFileSync('ffmpeg', ['-v','error','-y','-f','concat','-safe','0','-i',list,'-c','copy', path.join(OUT,'video_silent.mp4')]);
  files.forEach(f => fs.unlinkSync(f)); fs.unlinkSync(list);
  console.log('done', path.join(OUT,'video_silent.mp4'));
})();
