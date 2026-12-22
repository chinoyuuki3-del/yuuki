const {test} = require('node:test');
const assert = require('node:assert/strict');
const {createApp} = require('./server');
test('serves page and fixed API, rejects other paths', async () => {
  const server = createApp(async url => {
    assert.equal(url, 'https://example.com/');
    return {ok:true, text:async()=> '<title>hello</title>'};
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const base='http://127.0.0.1:'+server.address().port;
  try {
    assert.equal((await fetch(base)).status,200);
    const response=await fetch(base+'/api/demo');
    assert.equal((await response.json()).message,'hello');
    assert.equal((await fetch(base+'/api/demo?url=https://example.com')).status,404);
  } finally { await new Promise(resolve=>server.close(resolve)); }
});
