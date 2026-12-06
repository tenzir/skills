"""List active capture requirements in a pinned compiled OCSF schema. Standard library only."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("schema",type=Path)
p.add_argument("class_name")
p.add_argument("--version",required=True)
p.add_argument("--profile",action="append",default=[])
p.add_argument("--object",action="append",default=[],help="Include a selected nested object type")
a=p.parse_args()
s=json.loads(a.schema.read_text())
if s["version"]!=a.version:p.error("schema version mismatch")
root=s["classes"][a.class_name]
if set(a.profile)-set(root.get("profiles",[])):p.error("unsupported profile")
pending=[("classes",a.class_name)]+[("objects",k) for k in a.object]
out={}
while pending:
 group,key=pending.pop()
 label=group+"/"+key
 if label in out:continue
 node=s[group][key]
 choices={k.split('.')[0] for names in node.get('constraints',{}).values() for k in names}
 fields={}
 for name,t in node["attributes"].items():
  if t.get("profiles") and not set(t["profiles"]).intersection(a.profile):continue
  fields[name]={k:t[k] for k in ("type","requirement","is_array","object_type","profiles","sibling","description","deprecated") if k in t}
  if "enum" in t:fields[name]["enum"]={k:v.get("caption") for k,v in t["enum"].items()}
  if (t.get("requirement")=="required" or name in choices) and t.get("object_type") in s["objects"]:
   pending.append(("objects",t["object_type"]))
 out[label]={"constraints":node.get("constraints",{}),"fields":fields}
print(json.dumps(dict(version=a.version,class_uid=root["uid"],category_uid=root["category_uid"],profiles=a.profile,nodes=out),indent=2))
