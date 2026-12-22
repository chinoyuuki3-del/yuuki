'use strict';
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const page = fs.readFileSync(path.join(__dirname, 'index.html'));
const sites = Object.freeze({
  wikipedia: { name:'Wikipedia', url:'https://www.wikipedia.org/' },
  nasa: { name:'NASA', url:'https://www.nasa.gov/' },
  iana: { name:'IANA', url:'https://www.iana.org/' },
  example: { name:'Example.com', url:'https://example.com/' }
});
const allowedHosts = new Set([
  'www.wikipedia.org','www.nasa.gov','www.iana.org','example.com',
  'images-assets.nasa.gov','science.nasa.gov','www3.nasa.gov',
  'upload.wikimedia.org','www.wikimedia.org','commons.wikimedia.org'
]);
function allowedRequest(raw) {
  try {
    const u = new URL(raw);
    return u.protocol === 'https:' && !u.username && !u.password &&
      (!u.port || u.port === '443') && allowedHosts.has(u.hostname);
  } catch { return false; }
}
let rendering = false;
const cache = new Map();
async function renderPreview(site, offset) {
  const key = site + ':' + offset;
  const hit = cache.get(key);
  if (hit && Date.now() - hit.time < 60000) return hit.image;
  if (rendering) throw Object.assign(Error('描画中です。少し待ってください。'), { busy:true });
  rendering = true;
  let browser;
  try {
    const chromium = (await import('@sparticuz/chromium')).default;
    const {chromium: playwright} = require('playwright-core');
    const proxyUrl = process.env.HTTPS_PROXY || process.env.https_proxy;
    let proxy;
    if (proxyUrl) {
      const p = new URL(proxyUrl);
      proxy = {server:p.protocol+'//'+p.host};
      if (p.username) { proxy.username=decodeURIComponent(p.username); proxy.password=decodeURIComponent(p.password); }
    }
    browser = await playwright.launch({
      ...(proxy ? {proxy} : {}),
      executablePath: await chromium.executablePath(),
      args: chromium.args, headless:true, timeout:30000
    });
    const context = await browser.newContext({
      viewport:{width:1100,height:720}, deviceScaleFactor:1,
      ignoreHTTPSErrors:Boolean(proxy), javaScriptEnabled:false, serviceWorkers:'block', acceptDownloads:false
    });
    await context.route('**/*', route => allowedRequest(route.request().url())
      ? route.continue() : route.abort());
    const tab = await context.newPage();
    await tab.goto(sites[site].url, {waitUntil:'domcontentloaded', timeout:20000});
    await tab.waitForTimeout(1200);
    if (offset) await tab.evaluate(y => window.scrollTo(0, y), offset);
    const cdp = await context.newCDPSession(tab);
    const capture = await Promise.race([
      cdp.send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false}),
      new Promise((_,reject)=>{ const timer=setTimeout(()=>reject(Error('Capture timeout')),20000);timer.unref(); })
    ]);
    const image = Buffer.from(capture.data,'base64');
    if (cache.size >= 12) cache.delete(cache.keys().next().value);
    cache.set(key, {time:Date.now(),image});
    return image;
  } finally {
    if (browser) await browser.close().catch(()=>{});
    rendering = false;
  }
}
function createApp(renderer = renderPreview) {
  return http.createServer(async (req,res) => {
    res.setHeader('X-Content-Type-Options','nosniff');
    res.setHeader('Cache-Control','no-store');
    let url;
    try { url = new URL(req.url,'http://localhost'); }
    catch { res.writeHead(400);return res.end(); }
    if (req.method === 'GET' && url.pathname === '/') {
      res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});return res.end(page);
    }
    if (req.method === 'GET' && url.pathname === '/api/preview') {
      const site = url.searchParams.get('site');
      const offset = Number(url.searchParams.get('offset') || 0);
      if (!Object.hasOwn(sites,site) || !Number.isInteger(offset) || offset < 0 || offset > 3000) {
        res.writeHead(400);return res.end('Invalid site or offset');
      }
      try {
        const image = await renderer(site,offset);
        res.writeHead(200,{'Content-Type':'image/png'});return res.end(image);
      } catch (e) {
        console.error('Preview failed:',e.message);
        res.writeHead(e.busy ? 429 : 502,{'Content-Type':'text/plain; charset=utf-8'});
        return res.end(e.busy ? e.message : 'ページを描画できませんでした。別のサイトで試してください。');
      }
    }
    res.writeHead(404);res.end('Not found');
  });
}
if (require.main === module) {
  createApp().listen(Number(process.env.PORT || 3000),'0.0.0.0',()=>console.log('Preview server listening'));
}
module.exports = {createApp,allowedRequest};
