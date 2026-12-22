'use strict';
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const {randomBytes} = require('node:crypto');
const page = fs.readFileSync(path.join(__dirname,'index.html'));
const sites = Object.freeze({
  wikipedia:'https://www.wikipedia.org/',
  nasa:'https://www.nasa.gov/',
  iana:'https://www.iana.org/',
  example:'https://example.com/'
});
const hosts = new Set([
  'www.wikipedia.org','en.wikipedia.org','ja.wikipedia.org','de.wikipedia.org',
  'fr.wikipedia.org','es.wikipedia.org','ru.wikipedia.org',
  'www.nasa.gov','www.iana.org','example.com','images-assets.nasa.gov',
  'science.nasa.gov','www3.nasa.gov','upload.wikimedia.org',
  'www.wikimedia.org','commons.wikimedia.org'
]);
function allowedRequest(raw) {
  try {
    const u=new URL(raw);
    return u.protocol==='https:' && !u.username && !u.password &&
      (!u.port || u.port==='443') && hosts.has(u.hostname);
  } catch {return false;}
}
const pageHosts=new Set(['www.wikipedia.org','en.wikipedia.org','ja.wikipedia.org','de.wikipedia.org',
  'fr.wikipedia.org','es.wikipedia.org','ru.wikipedia.org','www.nasa.gov','www.iana.org','example.com']);
function allowedPage(raw){
  if(typeof raw!=='string' || raw.length>2048 || !allowedRequest(raw))return false;
  try{return pageHosts.has(new URL(raw).hostname);}catch{return false;}
}
function isLoginUrl(raw){
  try{return /(?:^|[^a-z0-9])(login|userlogin|log-in|signin|sign-in|oauth|authorize|authenticate|password)(?:[^a-z0-9]|$)/i.test(new URL(raw).pathname);}
  catch{return true;}
}
async function openBrowser(target) {
  const chromium=(await import('@sparticuz/chromium')).default;
  const {chromium:playwright}=require('playwright-core');
  const proxyUrl=process.env.HTTPS_PROXY || process.env.https_proxy;
  let proxy;
  if(proxyUrl){
    const p=new URL(proxyUrl);
    proxy={server:p.protocol+'//'+p.host};
    if(p.username){proxy.username=decodeURIComponent(p.username);proxy.password=decodeURIComponent(p.password);}
  }
  const browser=await playwright.launch({
    ...(proxy?{proxy}:{}),executablePath:await chromium.executablePath(),
    args:chromium.args.filter(a=>a!=='--disable-web-security' && a!=='--disable-site-isolation-trials'),headless:true,timeout:30000
  });
  try {
    const context=await browser.newContext({
      viewport:{width:1100,height:720},deviceScaleFactor:1,
      javaScriptEnabled:true,serviceWorkers:'block',acceptDownloads:false,
      ignoreHTTPSErrors:Boolean(proxy)
    });
    await context.route('**/*',route=>{
      const req=route.request();
      const isNavigation=req.isNavigationRequest();
      return req.method()==='GET' && allowedRequest(req.url()) &&
        (!isNavigation || (allowedPage(req.url()) && !isLoginUrl(req.url()))) ? route.continue() : route.abort();
    });
    await context.routeWebSocket('**/*',ws=>ws.close());
    const tab=await context.newPage();
    context.on('page',other=>{if(other!==tab)other.close().catch(()=>{});});
    await tab.goto(target,{waitUntil:'domcontentloaded',timeout:25000});
    await tab.waitForTimeout(800);
    return {
      async action(a){
        if(a.type==='click') await tab.mouse.click(a.x,a.y);
        else if(a.type==='scroll') await tab.mouse.wheel(0,a.dy);
        else if(a.type==='navigate'){
          await tab.goto(a.url,{waitUntil:'domcontentloaded',timeout:25000});
        }
        else if(a.type==='text'){
          const editable=await tab.evaluate(()=>{
            const e=document.activeElement;
            return !!e && (e.isContentEditable || e.tagName==='TEXTAREA' ||
              (e.tagName==='INPUT' && !['password','hidden','file'].includes(e.type))) &&
              !/(password|username|email|one-time-code|cc-)/i.test(e.autocomplete||'');
          });
          if(!editable)throw Error('この入力欄には入力できません。');
          await tab.keyboard.insertText(a.text);
        }
        else if(a.type==='key') await tab.keyboard.press(a.key);
        else if(a.type==='back') await tab.goBack({waitUntil:'domcontentloaded',timeout:12000}).catch(()=>{});
        else if(a.type==='forward') await tab.goForward({waitUntil:'domcontentloaded',timeout:12000}).catch(()=>{});
        else if(a.type==='reload') await tab.reload({waitUntil:'domcontentloaded',timeout:15000}).catch(()=>{});
        await tab.waitForTimeout(700);
      },
      async capture(){
        let lastError;
        for(let attempt=0;attempt<4;attempt++){
          let cdp,timer;
          try{
            cdp=await context.newCDPSession(tab);
            const shot=await Promise.race([
              cdp.send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false}),
              new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('Capture timeout')),20000);})
            ]);
            return {image:Buffer.from(shot.data,'base64'),url:tab.url()};
          }catch(e){lastError=e;await tab.waitForTimeout(700).catch(()=>{});}
          finally{clearTimeout(timer);if(cdp)await cdp.detach().catch(()=>{});}
        }
        throw lastError;
      },
      close:()=>browser.close()
    };
  }catch(e){await browser.close().catch(()=>{});throw e;}
}
function validAction(a){
  if(!a || typeof a!=='object')return false;
  if(a.type==='navigate')return allowedPage(a.url) && !isLoginUrl(a.url);
  if(a.type==='click')return Number.isInteger(a.x)&&a.x>=0&&a.x<1100&&Number.isInteger(a.y)&&a.y>=0&&a.y<720;
  if(a.type==='scroll')return Number.isInteger(a.dy)&&Math.abs(a.dy)<=1500;
  if(a.type==='text')return typeof a.text==='string'&&a.text.length>0&&a.text.length<=200;
  if(a.type==='key')return ['Enter','Backspace','Tab','Escape','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Home','End'].includes(a.key);
  return ['back','forward','reload'].includes(a.type);
}
function readBody(req){
  return new Promise((resolve,reject)=>{
    let data='';
    req.on('data',chunk=>{data+=chunk;if(data.length>2048){reject(Error('Body too large'));req.destroy();}});
    req.on('end',()=>{try{resolve(JSON.parse(data||'{}'));}catch{reject(Error('Invalid JSON'));}});
    req.on('error',reject);
  });
}
function createApp(factory=openBrowser){
  const sessions=new Map();
  let opening=false;
  async function close(id){
    const s=sessions.get(id);
    if(!s)return;
    sessions.delete(id);
    await s.browser.close().catch(()=>{});
  }
  const sweep=setInterval(()=>{
    const now=Date.now();
    for(const [id,s] of sessions)if(!s.busy && (now-s.last>90000 || now-s.created>300000))void close(id);
  },15000);
  sweep.unref();
  function json(res,code,data){
    res.writeHead(code,{'Content-Type':'application/json; charset=utf-8'});
    res.end(JSON.stringify(data));
  }
  function shot(res,id,result){
    res.writeHead(200,{'Content-Type':'image/png','X-Session-Id':id,'X-Page-Url':encodeURIComponent(result.url)});
    res.end(result.image);
  }
  const server=http.createServer(async(req,res)=>{
    res.setHeader('X-Content-Type-Options','nosniff');
    res.setHeader('Cache-Control','no-store');
    const url=new URL(req.url,'http://localhost');
    if(req.method==='GET' && url.pathname==='/'){
      res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});return res.end(page);
    }
    if(req.method!=='POST' || !['/api/session','/api/action','/api/close'].includes(url.pathname))
      return json(res,404,{error:'Not found'});
    if(req.headers['sec-fetch-site']==='cross-site' || !req.headers['content-type']?.startsWith('application/json'))
      return json(res,403,{error:'リクエストを拒否しました。'});
    let body;
    try{body=await readBody(req);}catch{return json(res,400,{error:'入力が無効です。'});}
    if(url.pathname==='/api/session'){
      const target=body && (body.url || (Object.hasOwn(sites,body.site) ? sites[body.site] : ''));
      if(!allowedPage(target) || isLoginUrl(target))return json(res,400,{error:'対応する公開サイトの HTTPS URL を入力してください。ログインは元サイトで開いてください。'});
      if(opening || sessions.size)return json(res,429,{error:'ブラウザ使用中です。少し待ってから試してください。'});
      opening=true;
      let browser;
      try{
        browser=await factory(target);
        const result=await browser.capture();
        const id=randomBytes(32).toString('hex');
        sessions.set(id,{browser,last:Date.now(),created:Date.now(),busy:false});
        return shot(res,id,result);
      }catch(e){
        if(browser)await browser.close().catch(()=>{});
        console.error('Browser open failed');
        return json(res,502,{error:'サイトを開けませんでした。'});
      }finally{opening=false;}
    }
    const id=req.headers['x-session-id'];
    const s=sessions.get(id);
    if(!s)return json(res,410,{error:'接続が切れました。もう一度開いてください。'});
    if(s.busy)return json(res,429,{error:'操作中です。少し待ってください。'});
    if(url.pathname==='/api/close'){await close(id);return json(res,200,{ok:true});}
    if(!validAction(body))return json(res,400,{error:'操作が無効です。'});
    s.busy=true;
    try{
      await s.browser.action(body);
      const result=await s.browser.capture();
      s.last=Date.now();
      return shot(res,id,result);
    }catch(e){
      console.error('Browser action failed');
      await close(id);
      return json(res,502,{error:'操作できませんでした。もう一度開いてください。'});
    }finally{s.busy=false;}
  });
  server.on('close',()=>{clearInterval(sweep);for(const id of sessions.keys())void close(id);});
  return server;
}
if(require.main===module)createApp().listen(Number(process.env.PORT||3000),'0.0.0.0',()=>console.log('Interactive preview listening'));
module.exports={createApp,allowedRequest,allowedPage,isLoginUrl,validAction};
