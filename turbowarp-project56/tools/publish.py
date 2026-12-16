"""Build the next release locally. Commit both files together to publish it."""
from pathlib import Path
import sys
from build_project import build
root=Path(__file__).resolve().parents[1]
if len(sys.argv)!=2:
    raise SystemExit('使い方: python tools/publish.py 編集したプロジェクト.sb3')
manifest=root/'version.txt'
version=int(manifest.read_text().strip())+1
output=root/'releases'/f'project-{version}.sb3'
if output.exists(): raise SystemExit('このバージョンはすでに存在します。')
build(Path(sys.argv[1]),output,version)
temp=manifest.with_suffix('.tmp'); temp.write_text(str(version),encoding='ascii'); temp.replace(manifest)
print(f'公開準備完了: {output.relative_to(root)} と version.txt を一緒にコミットしてください。')
