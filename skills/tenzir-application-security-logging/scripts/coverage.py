"""Inspect resolved OCSF 1.10.0 fields. Pass dotted object paths to expand."""
import gzip,json,argparse
from pathlib import Path
ref=Path(__file__).resolve().parents[1]/'references'
schema=json.loads(gzip.decompress((ref/'inventory.json.gz').read_bytes()))
def fields(uid,profiles=(),paths=()):
    root=schema['classes'][str(uid)]
    if set(profiles)-set(root.get('profiles',[])):raise ValueError('unsupported profile')
    nodes={}
    def visit(node,path):
        attrs={k:v for k,v in node.get('attributes',{}).items() if not v.get('profile') or v['profile'] in profiles}
        nodes[path]={'constraints':node.get('constraints',{}),'fields':attrs}
    visit(root,'')
    for path in paths:
        parent=''
        for part in path.split('.'):
            obj=nodes[parent]['fields'][part]['object']
            parent=(parent+'.'+part).lstrip('.')
            visit(schema['objects'][obj],parent)
    return nodes
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('uid')
    p.add_argument('--profile',action='append',default=[])
    p.add_argument('--expand',action='append',default=[])
    a=p.parse_args()
    print(json.dumps(fields(a.uid,a.profile,a.expand),indent=2))
