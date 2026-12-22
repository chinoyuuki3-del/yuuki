'use strict';
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const page = fs.readFileSync(path.join(__dirname, 'index.html'));
const destination = 'https://example.com/';
function createApp(fetchPublic = fetch) {
  return http.createServer(async (req, res) => {
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('Cache-Control', 'no-store');
    if (req.method === 'GET' && req.url === '/') {
      res.writeHead(200, {'Content-Type':'text/html; charset=utf-8'});
      return res.end(page);
    }
    if (req.method === 'GET' && req.url === '/api/demo') {
      res.setHeader('Content-Type','application/json; charset=utf-8');
      try {
        const response = await fetchPublic(destination, {
          headers: {'User-Agent':'render-server-demo','Accept':'text/html'},
          signal: AbortSignal.timeout(10000), redirect:'error'
        });
        if (!response.ok) throw Error('Upstream HTTP ' + response.status);
        const html = await response.text();
        const message = (html.match(/<title[^>]*>([^<]*)<\/title>/i)?.[1] || 'ページを取得しました').trim().slice(0, 1000);
        return res.end(JSON.stringify({
          environment: process.env.RENDER === 'true' ? 'Render' : 'ローカルまたは他のサーバー',
          destination, message
        }));
      } catch (error) {
        console.error('Public API request failed:', error.message);
        res.writeHead(502);
        return res.end(JSON.stringify({error:'公開ページ に接続できませんでした。'}));
      }
    }
    res.writeHead(404);res.end('Not found');
  });
}
if (require.main === module) {
  const port = Number(process.env.PORT || 3000);
  createApp().listen(port, '0.0.0.0', () => console.log('Listening on port ' + port));
}
module.exports = {createApp};
