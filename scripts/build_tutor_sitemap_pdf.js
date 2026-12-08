// PDF карты сайта репетиторов: один лист, размер под содержимое.
// Запуск: NODE_PATH=$(npm root -g) node scripts/build_tutor_sitemap_pdf.js [out.pdf]
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const root = path.resolve(__dirname, '..');
const out = process.argv[2] || path.join(root, 'vault/40-reports/2026-12-08-karta-sajta-tyutory.pdf');
const CSS = "body{max-width:1100px;margin:0 auto;padding:28px}.f{display:none}summary{list-style:none}summary::-webkit-details-marker{display:none}summary,.leaf{cursor:default}";
(async () => {
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1156, height: 800 } });
  await pg.goto('file://' + path.join(root, 'docs/html/tutor-sitemap.html'));
  await pg.addStyleTag({ content: CSS });
  await pg.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
  const h = await pg.evaluate(() => document.documentElement.scrollHeight);
  await pg.pdf({ path: out, width: '1156px', height: (h + 2) + 'px', printBackground: true, pageRanges: '1', margin: { top: '0', bottom: '0', left: '0', right: '0' } });
  await b.close(); console.log(out, 1156, h);
})();
