const {test}=require('node:test');
const assert=require('node:assert/strict');
const {createApp,allowedRequest,allowedPage,isLoginUrl,validAction}=require('./server');
test('only approved HTTPS hosts and bounded actions',()=>{
  assert.equal(allowedRequest('https://ja.wikipedia.org/'),true);
  for(const url of ['http://127.0.0.1/','https://example.com.evil.test/','https://example.com@evil.test/','file:///etc/passwd'])
    assert.equal(allowedRequest(url),false);
  assert.equal(validAction({type:'click',x:1100,y:0}),false);
  assert.equal(validAction({type:'click',x:50,y:30}),true);
});
test('session lifecycle and input validation',async()=>{
  let closed=false,actions=[];
  const server=createApp(async()=>({
    action:async a=>actions.push(a),
    capture:async()=>({image:Buffer.from('png'),url:'https://example.com/'}),
    close:async()=>{closed=true;}
  }));
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const base='http://127.0.0.1:'+server.address().port;
  const post=(path,body,id)=>fetch(base+path,{method:'POST',headers:{
    'Content-Type':'application/json',...(id?{'X-Session-Id':id}:{})
  },body:JSON.stringify(body)});
  try{
    assert.equal((await fetch(base)).status,200);
    assert.equal((await post('/api/session',{site:'http://localhost'})).status,400);
    const r=await post('/api/session',{site:'example'}),id=r.headers.get('X-Session-Id');
    assert.equal(r.status,200);assert.ok(id);
    assert.equal((await post('/api/session',{site:'example'})).status,429);
    assert.equal((await post('/api/action',{type:'click',x:42,y:12},id)).status,200);
    assert.equal(actions.length,1);
    assert.equal((await post('/api/action',{type:'navigate',url:'http://localhost'},id)).status,400);
    assert.equal((await post('/api/close',{},id)).status,200);assert.ok(closed);
    assert.equal((await post('/api/action',{type:'back'},id)).status,410);
  }finally{await new Promise(r=>server.close(r));}
});

test('URL navigation and login protection',()=>{
  assert.equal(allowedPage('https://ja.wikipedia.org/wiki/東京'),true);
  assert.equal(validAction({type:'navigate',url:'https://www.iana.org/domains/reserved'}),true);
  assert.equal(validAction({type:'navigate',url:'https://127.0.0.1/'}),false);
  assert.equal(validAction({type:'navigate',url:'https://en.wikipedia.org/wiki/Special:UserLogin'}),false);
  assert.equal(isLoginUrl('https://www.nasa.gov/login'),true);
});
