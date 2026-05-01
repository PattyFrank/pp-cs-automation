/**
 * render-heatmap.js
 *
 * Renders the QBR US heatmap as a PNG, ready to upload to Canva as the
 * Sign-Ups by State map (page 7 of the QBR template).
 *
 * Usage:
 *   node render-heatmap.js <data.json> <out.png>
 *
 * Where <data.json> is a JSON file with:
 *   {
 *     "title": "Patient sign-ups across the country: October–December 2025",
 *     "signups": { "AZ": 1, "CA": 7, "FL": 4, ... }
 *   }
 *
 * Output:
 *   - PNG file at <out.png> (1120 × 600, 2x DPI for Canva crispness)
 *   - Logs the per-state count and total to stdout
 */

const puppeteer = require('puppeteer');
const fs = require('fs');
const path = require('path');

async function main() {
  const [, , dataPath, outPath] = process.argv;
  if (!dataPath || !outPath) {
    console.error('Usage: node render-heatmap.js <data.json> <out.png>');
    process.exit(1);
  }

  const data = JSON.parse(fs.readFileSync(dataPath, 'utf-8'));
  const signups = data.signups || {};
  const title = data.title || 'Patient sign-ups across the country';

  // Build a self-contained HTML that uses the same color palette + d3/topojson logic
  // as the master heatmap-template, but as a clean stand-alone page (the bundled
  // Canva export is too brittle for headless rendering).
  const html = `<!DOCTYPE html>
<html><head><meta charset="utf-8">
<title>QBR Heatmap</title>
<style>
  body { margin: 0; padding: 32px 56px; background: #FFFFFF; font-family: 'Manrope', system-ui, sans-serif; }
  .slide { width: 1120px; }
  h1 { font-size: 28px; font-weight: 700; color: #183857; letter-spacing: -0.01em; margin: 0 0 16px; }
  h1 .after { font-weight: 500; color: #314D69; }
  svg.us-map { width: 100%; height: auto; display: block; overflow: visible; }
  .state { fill: #C9E6E7; stroke: #FFFFFF; stroke-width: 1.25px; stroke-linejoin: round; }
  .state.l1 { fill: #A9DCDE; }
  .state.l2 { fill: #72CBCF; }
  .state.l3 { fill: #59B6BE; }
  .state.l4 { fill: #419DA5; }
  .abbr { font-size: 9.5px; font-weight: 600; fill: #FFFFFF; text-anchor: middle; pointer-events: none; letter-spacing: 0.02em; }
  .abbr.dark { fill: #183857; }
  .count { font-weight: 700; fill: #183857; text-anchor: middle; pointer-events: none; letter-spacing: -0.01em; }
  .count.on-dark { fill: #FFFFFF; }
  .legend { display: flex; align-items: center; gap: 14px; margin-top: 12px; font-size: 12px; color: #314D69; }
  .legend .swatches { display: flex; gap: 2px; }
  .legend .sw { width: 26px; height: 12px; border-radius: 2px; }
  .legend .lbl { color: #787B8D; }
</style>
</head>
<body>
<div class="slide">
  <h1>${title.split(':')[0]}:<span class="after">${title.includes(':') ? ' ' + title.split(':').slice(1).join(':') : ''}</span></h1>
  <div id="map"></div>
  <div class="legend">
    <span class="lbl">Sign-ups</span>
    <div class="swatches">
      <div class="sw" style="background:#C9E6E7"></div>
      <div class="sw" style="background:#A9DCDE"></div>
      <div class="sw" style="background:#72CBCF"></div>
      <div class="sw" style="background:#59B6BE"></div>
      <div class="sw" style="background:#419DA5"></div>
    </div>
    <span class="lbl">Low → High</span>
  </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/d3@7"></script>
<script src="https://cdn.jsdelivr.net/npm/topojson-client@3"></script>
<script>
const SIGNUPS = ${JSON.stringify(signups)};
const FIPS_TO_ABBR = {"01":"AL","02":"AK","04":"AZ","05":"AR","06":"CA","08":"CO","09":"CT","10":"DE","11":"DC","12":"FL","13":"GA","15":"HI","16":"ID","17":"IL","18":"IN","19":"IA","20":"KS","21":"KY","22":"LA","23":"ME","24":"MD","25":"MA","26":"MI","27":"MN","28":"MS","29":"MO","30":"MT","31":"NE","32":"NV","33":"NH","34":"NJ","35":"NM","36":"NY","37":"NC","38":"ND","39":"OH","40":"OK","41":"OR","42":"PA","44":"RI","45":"SC","46":"SD","47":"TN","48":"TX","49":"UT","50":"VT","51":"VA","53":"WA","54":"WV","55":"WI","56":"WY"};
const LABEL_NUDGE = { NH:{dx:8,dy:-4}, VT:{dx:-8,dy:-4}, MA:{dx:14,dy:0}, RI:{dx:16,dy:6}, CT:{dx:6,dy:10}, NJ:{dx:14,dy:6}, DE:{dx:14,dy:6}, MD:{dx:18,dy:14}, DC:{dx:22,dy:18}, FL:{dx:30,dy:-8}, LA:{dx:-10,dy:-4}, MI:{dx:8,dy:16}, HI:{dx:0,dy:-4} };
const SMALL_STATES = new Set(["RI","CT","NJ","DE","MD","DC","MA","NH","VT"]);
function level(n){ if(!n) return ""; if(n===1) return "l1"; if(n<=3) return "l2"; if(n<=6) return "l3"; return "l4"; }

(async () => {
  const us = await fetch('https://cdn.jsdelivr.net/npm/us-atlas@3/states-10m.json').then(r => r.json());
  const statesFC = topojson.feature(us, us.objects.states);
  const W = 1008, H = 560;
  const projection = d3.geoAlbersUsa().fitSize([W, H], statesFC);
  const path = d3.geoPath(projection);
  const svgNS = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(svgNS, "svg");
  svg.setAttribute("class", "us-map");
  svg.setAttribute("viewBox", \`0 0 \${W} \${H}\`);
  svg.setAttribute("preserveAspectRatio", "xMidYMid meet");
  const shapeG = document.createElementNS(svgNS, "g");
  const labelG = document.createElementNS(svgNS, "g");

  statesFC.features.forEach(f => {
    const abbr = FIPS_TO_ABBR[f.id];
    const count = SIGNUPS[abbr] ?? 0;
    const cls = level(count);
    const p = document.createElementNS(svgNS, "path");
    p.setAttribute("d", path(f));
    p.setAttribute("class", \`state \${cls}\`);
    shapeG.appendChild(p);
  });

  statesFC.features.forEach(f => {
    const abbr = FIPS_TO_ABBR[f.id];
    const count = SIGNUPS[abbr] ?? 0;
    const cls = level(count);
    const centroid = path.centroid(f);
    if (!centroid || isNaN(centroid[0])) return;
    const nudge = LABEL_NUDGE[abbr] || { dx: 0, dy: 0 };
    const darkText = cls === "" || cls === "l1";
    const cx = centroid[0] + nudge.dx;
    const cy = centroid[1] + nudge.dy;

    if (count > 0) {
      const numSize = count >= 10 ? 18 : 20;
      const num = document.createElementNS(svgNS, "text");
      num.setAttribute("class", \`count \${darkText ? "" : "on-dark"}\`);
      num.setAttribute("x", cx);
      num.setAttribute("y", cy - 1);
      num.setAttribute("font-size", numSize);
      num.textContent = count;
      labelG.appendChild(num);
      const ab = document.createElementNS(svgNS, "text");
      ab.setAttribute("class", \`abbr \${darkText ? "dark" : ""}\`);
      ab.setAttribute("x", cx);
      ab.setAttribute("y", cy + 12);
      ab.textContent = abbr;
      labelG.appendChild(ab);
    } else {
      const ab = document.createElementNS(svgNS, "text");
      ab.setAttribute("class", "abbr");
      ab.setAttribute("x", cx);
      ab.setAttribute("y", cy + 3);
      ab.textContent = abbr;
      labelG.appendChild(ab);
    }
  });

  svg.appendChild(shapeG);
  svg.appendChild(labelG);
  document.getElementById('map').appendChild(svg);
  window.__mapReady = true;
})();
</script>
</body></html>`;

  const tmpHtml = path.resolve(path.dirname(path.resolve(outPath)), '_heatmap-render.html');
  fs.writeFileSync(tmpHtml, html);

  const browser = await puppeteer.launch({ args: ['--no-sandbox'] });
  const page = await browser.newPage();
  await page.setViewport({ width: 1232, height: 720, deviceScaleFactor: 2 });
  await page.goto('file://' + tmpHtml, { waitUntil: 'networkidle0' });
  await page.waitForFunction('window.__mapReady === true', { timeout: 15000 });

  const slide = await page.$('.slide');
  await slide.screenshot({ path: outPath, omitBackground: false });
  await browser.close();

  fs.unlinkSync(tmpHtml);

  const total = Object.values(signups).reduce((a, b) => a + b, 0);
  const states = Object.values(signups).filter(v => v > 0).length;
  console.log(`✓ Rendered ${outPath}`);
  console.log(`  ${states} states · ${total} total sign-ups`);
}

main().catch(e => { console.error(e); process.exit(1); });
