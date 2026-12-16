"""Publish a Project56 release from an owner-created GitHub Release."""
import json, re, os, sys, tempfile, zipfile
from pathlib import Path
from urllib.parse import quote, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from build_project import build

REPO = 'chinoyuuki3-del/yuuki'
OWNER = REPO.split('/')[0]
BASE = f'https://raw.githubusercontent.com/{REPO}/main/turbowarp-project56/'
LIMIT = 25 * 1024 * 1024
MAX_EXPANDED = 100 * 1024 * 1024
ALLOWED_HOSTS = {'github.com','raw.githubusercontent.com','release-assets.githubusercontent.com','objects.githubusercontent.com','api.github.com'}
TAG = re.compile(r'project56-v([1-9][0-9]{0,5})\Z')
OLD = re.compile(r'project-[1-9][0-9]{0,5}\.sb3\Z')

class GitHubRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        u = urlsplit(newurl)
        if u.scheme != 'https' or u.hostname not in ALLOWED_HOSTS or u.username or u.password or u.port not in (None,443):
            raise ValueError('GitHub以外への転送は許可されません')
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def validate_sb3(path):
    if path.stat().st_size > LIMIT: raise ValueError('ファイルは25MBまで')
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if names.count('project.json') != 1 or len(names) > 5000 or sum(x.file_size for x in z.infolist()) > MAX_EXPANDED:
            raise ValueError('SB3の構造またはサイズが不正です')
        data=json.loads(z.read('project.json'))
        if not isinstance(data.get('targets'),list) or not data['targets'] or not data['targets'][0].get('isStage'):
            raise ValueError('Scratch/TurboWarpのSB3ではありません')
        if z.testzip() is not None: raise ValueError('SB3が破損しています')

def input_from_event(event):
    if event.get('repository',{}).get('full_name','').lower()!=REPO.lower() or event.get('sender',{}).get('login','').lower()!=OWNER.lower():
        raise ValueError('このリポジトリの所有者だけが更新できます')
    release=event['release']; tag=release['tag_name']; m=TAG.fullmatch(tag)
    if not m or release.get('draft') or release.get('prerelease'): raise ValueError('正式版のタグは project56-v3 の形式にしてください')
    version=int(m[1])
    assets=[x for x in release.get('assets',[]) if str(x.get('name','')).lower().endswith('.sb3')]
    if len(assets)>1: raise ValueError('SB3の添付は1個にしてください')
    body=release.get('body') or ''
    urls=re.findall(r'^URL:\s*(\S+)\s*$',body,re.MULTILINE|re.IGNORECASE)
    if len(urls)>1: raise ValueError('URLは1個にしてください')
    if assets:
        asset=assets[0]; name=asset['name']
        if not name or '/' in name or '\\' in name or not 0<asset.get('size',0)<=LIMIT: raise ValueError('添付ファイルが不正です')
        url=f'https://github.com/{REPO}/releases/download/{quote(tag,safe="")}/{quote(name,safe="")}'
    elif urls:
        url=urls[0]
        if not re.fullmatch(re.escape(BASE+'incoming/')+r'[A-Za-z0-9_-][A-Za-z0-9_.-]*\.sb3',url):
            raise ValueError('URLは専用incomingフォルダにアップロード済みのSB3のRaw URLにしてください')
    else: raise ValueError('SB3を添付するか、URLを入力してください')
    return version,url

def download(url,path):
    opener=build_opener(GitHubRedirect())
    with opener.open(Request(url,headers={'User-Agent':'Project56-Release-Publisher'}),timeout=45) as response, path.open('wb') as out:
        total=0
        while True:
            chunk=response.read(65536)
            if not chunk: break
            total+=len(chunk)
            if total>LIMIT: raise ValueError('ファイルは25MBまで')
            out.write(chunk)

def publish(root,version,source):
    current=int((root/'version.txt').read_text().strip())
    if isinstance(version,bool) or not isinstance(version,int) or not current<version<=999999: raise ValueError(f'新バージョンは現在のv{current}より大きくしてください')
    validate_sb3(source)
    releases=root/'releases'; releases.mkdir(exist_ok=True)
    out=releases/f'project-{version}.sb3'
    if out.exists(): raise ValueError('その版はすでに存在します')
    with tempfile.TemporaryDirectory(dir=root) as td:
        temp=Path(td)/'new.sb3'; build(source,temp,version); validate_sb3(temp)
        temp.replace(out)
    (root/'latest.json').write_text(json.dumps({'version':version,'download_url':BASE+f'releases/project-{version}.sb3'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (root/'version.txt').write_text(str(version),encoding='ascii')
    for old in releases.iterdir():
        if old.is_file() and OLD.fullmatch(old.name) and old!=out: old.unlink()
    print(f'準備完了: v{version}。旧配布データはGit履歴から復元できます。')

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    event=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
    version,url=input_from_event(event)
    if version<=int((root/'version.txt').read_text()): raise ValueError('新しいバージョン番号を指定してください')
    with tempfile.TemporaryDirectory() as td:
        source=Path(td)/'upload.sb3'; download(url,source); publish(root,version,source)
