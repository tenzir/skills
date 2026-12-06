"""Rebuild from tenzir-ocsf resolved YAML with PyYAML."""
from pathlib import Path
import csv,gzip,json,sys,yaml
base=Path(sys.argv[1])
ref=Path(__file__).resolve().parents[1]/'references'
def read(p):
    return yaml.load(p.read_text(),Loader=getattr(yaml,'CBaseLoader',yaml.BaseLoader))
s={'version':read(base/'v1.10.0/version.yaml')}
assert s['version']['source']['commit']=='2d209039d9c476ab76e83fb58b6f99374d40a994'
for group in ['classes','objects']:
    nodes=s[group]={}
    for x in read(base/f'v1.10.0/{group}.yaml')[group]:
        if group=='classes' and 'uid' not in x: continue
        a=read(base/x['path'])
        key=x['uid'] if group=='classes' else x['name']
        assert key not in nodes
        nodes[key]=a
s['profiles']=read(base/'v1.10.0/profiles.yaml')
(ref/'inventory.json.gz').write_bytes(gzip.compress(json.dumps(s).encode(),mtime=0))
with (ref/'activities.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['class_uid','class','activity_id','activity','supported_profiles','deprecated_since','applicable','reason','producer'])
    for uid,a in s['classes'].items():
        for i,v in a['attributes']['activity_id']['enum'].items():
            w.writerow([uid,a['caption'],i,(v['caption'] if isinstance(v,dict) else v),' '.join(a.get('profiles',[])),a.get('deprecated',{}).get('since',''),'','',''])
print(len(s['classes']),len(s['objects']))
