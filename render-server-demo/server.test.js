const {test} = require('node:test');
const assert = require('node:assert/strict');
const {createApp,allowedRequest} = require('./server');
test('only approved HTTPS hosts are requested',()=>{
  assert.equal(allowedRequest('https://www.wikipedia.org/'),true);
  for(const url of ['http://127.0.0.1/','https://example.com.evil.test/','https://example.com@evil.test/','file:///etc/passwd'])
    assert.equal(allowedRequest(url),false);
});
test('serves preview and rejects invalid input',async()=>{
  const server=createApp(async(site,offset)=>Buffer.from(site+':'+offset));
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const base='http://127.0.0.1:'+server.address().port;
  try {
    assert.equal((await fetch(base)).status,200);
    assert.equal(await (await fetch(base+'/api/preview?site=nasa&offset=600')).text(),'nasa:600');
    assert.equal((await fetch(base+'/api/preview?site=http://localhost')).status,400);
    assert.equal((await fetch(base+'/api/preview?site=nasa&offset=-1')).status,400);
  }finally{await new Promise(resolve=>server.close(resolve));}
});
