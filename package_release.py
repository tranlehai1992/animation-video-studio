"""Package the skill directory for sharing. Usage: python package_release.py 1.1"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import argparse,re
p=argparse.ArgumentParser();p.add_argument('version');a=p.parse_args()
if not re.fullmatch(r'\d+\.\d+(?:\.\d+)?',a.version):p.error('Version must be numeric x.y or x.y.z')
root=Path(__file__).resolve().parent;src=root/'animation-video-studio'
out=root/f'Animation-Video-Studio-v{a.version}.zip'
if out.exists():p.error('Version archive exists; choose a new version')
skip={'.git','__pycache__','node_modules','.venv','work','raw','preview','segments'}
with ZipFile(out,'w',ZIP_DEFLATED,compresslevel=6) as z:
 for f in sorted(src.rglob('*')):
  if not f.is_file() or f.is_symlink() or any(x in skip or x.startswith('.env') for x in f.relative_to(src).parts):continue
  if f.suffix in ('.pyc','.onnx','.wav','.mp3','.m4a','.aac','.flac','.ogg','.zip','.safetensors','.pt','.pth'):continue
  z.write(f,f.relative_to(root))
with ZipFile(out) as z:
 assert z.testzip() is None and 'animation-video-studio/SKILL.md' in z.namelist()
 print(f'{out.name}: {len(z.namelist())} files')
