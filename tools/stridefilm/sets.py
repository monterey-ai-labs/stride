"""Fetch public domain natural textures for close-focus animation."""
from pathlib import Path
import urllib.request as web
from concurrent.futures import ThreadPoolExecutor
import json
root=Path('.local/stridefilm')
def source(url):
 with web.urlopen(web.Request(url,headers={'User-Agent':'Moonshot, local 3D animation'}),timeout=75) as src:
  return src.read()
def get(key):
 name,kind=key
 data=json.loads(source('https://api.polyhaven.com/files/'+name))
 if kind=='hdr':
  files={name+'.hdr':data['hdri']['4k']['hdr']}
 elif kind=='gltf':
  d=data['gltf']['1k']['gltf']
  files={name+'.gltf':d,**d['include']}
 else:
  files={name+'_'+tex+'.jpg':data[tex]['2k']['jpg'] for tex in ['Diffuse','Rough','nor_gl'] if tex in data}
 for filename,info in files.items():
  path=root/filename
  if path.exists() and path.stat().st_size==info.get('size'):continue
  path.parent.mkdir(exist_ok=True,parents=True)
  path.write_bytes(source(info['url']))
  print(filename,path.stat().st_size,flush=True)
with ThreadPoolExecutor(max_workers=6) as workers:
 list(workers.map(get,[('lakeside_sunrise','hdr'),('art_studio','hdr'),('natural_walnut_veneer','texture'),('rough_concrete','texture'),('binder_notebook','gltf'),('potted_plant_02','gltf')]))
with ThreadPoolExecutor(max_workers=4) as workers:
 list(workers.map(get,[('rubber_duck_toy','gltf'),('white_maple_veneer','texture'),('lythwood_lounge','hdr')]))
