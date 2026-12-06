"""Check the guidance and worksheet against tenzir-ocsf 1.10.0."""
import csv
import re
from pathlib import Path

from coverage import VERSION, fields, index, node

assert VERSION == "1.10.0", "Run these examples with OCSF_VERSION=1.10.0"
ref = Path(__file__).resolve().parents[1] / "references"
schema = {group: {k: node(group, k) for k in index(group)}
          for group in ("classes", "objects")}
current = {k for k, n in schema["classes"].items()
           if 1000 <= int(k) < 9000 and not n.get("deprecated")}
assert len(current) == 58
scenarios = (ref / "security-scenarios.md").read_text()
risks = re.findall(r"^- \*\*Possible OCSF classes\*\* — (.*)$", scenarios, re.M)
assert len(risks) == scenarios.count("- **Test**") == 31
assert all(set(ids.split(", ")) <= current for ids in risks)
pairs = {(k, i) for k, n in schema["classes"].items()
         for i in n["attributes"]["activity_id"]["enum"]}
for g in ('objects','classes'):
 for n in schema[g].values():
  for v in n.get('attributes',{}).values():
   if 'object' in v:assert v['object'] in schema['objects']
for k in current:
 for profile in schema['classes'][k].get('profiles',[]):
  fields(k,[profile])
assert 'device' not in fields(6002)['']['fields']
h=fields(6002,['host'],['device','application'])
assert h['']['fields']['device']['requirement']=='recommended'
assert h['device']['fields']['type_id']['requirement']=='required'
assert 'hostname' in h['device']['constraints']['at_least_one']
assert set(h['application']['constraints']['at_least_one'])=={'uid','name'}
assert set(fields(4009,paths=['email'])['email']['constraints']['at_least_one'])=={'from','to'}
for uid,names in [(6003,'api actor src_endpoint'),(4009,'direction_id email'),(3007,'user'),(3006,'group'),(3008,'iam_role')]:
 for k in names.split():assert fields(uid)['']['fields'][k]['requirement']=='required'
for uid,i,label in [(6002,3,'Start'),(6002,4,'Stop'),(4009,1,'Send'),(6008,1,'General Error'),(3007,16,'Assign Roles'),(3006,12,'Assign Roles'),(3008,4,'Assign Privileges')]:
 value = fields(uid)['']['fields']['activity_id']['enum'][str(i)]
 assert (value['caption'] if isinstance(value, dict) else value) == label
print('PASS',len(current),'current core classes,',sum(k in current and i not in ('0','99') for k,i in pairs),'named activities,',len(risks),'scenario rows')
for uid in current:
    f=fields(uid,paths=['metadata.product'])
    assert f['']['fields']['severity_id']['requirement']=='required'
    assert f['metadata']['fields']['version']['requirement']=='required'
assert 'risk_score' not in fields(6002)['']['fields']
sec=fields(6002,['security_control'])['']['fields']
def caption(v):return v['caption'] if isinstance(v,dict) else v
assert caption(sec['risk_level_id']['enum']['0'])=='Info'
assert caption(sec['severity_id']['enum']['0'])=='Unknown'
assert 'risk_score' in fields(2004)['']['fields']
xff=fields(4002,paths=['http_request'])['http_request']['fields']['x_forwarded_for']
assert xff['type']=='ip_t' and xff['array']=='true'
pod=fields(6002,['host','container'],['device.container'])['device.container']
assert pod['fields']['pod_uuid']['type']=='uuid_t'
assert set(pod['constraints']['at_least_one'])=={'name','uid'}
print('PASS severity, metadata, risk profiles, XFF and nested container checks')

from pathlib import Path
import subprocess,sys,io,json
from worksheet import constraints
scripts=Path(__file__).resolve().parent
def worksheet(*args):
    raw=subprocess.check_output([sys.executable,str(scripts/'worksheet.py'),*args],text=True)
    return {r['path']:r for r in csv.DictReader(io.StringIO(raw))}
patch=worksheet('5004','changed','--expand','device.os')
for path in ['device.os.sp_name','device.os.sp_ver','device.os.version']:
    assert 'at_least_one(device.os.sp_name,device.os.sp_ver,device.os.version)' in patch[path]['alternatives']
assert '[unexpanded]' in worksheet('5004','changed')['device']['alternatives']
for active in (False,True):
    ps=['host']+(['physical_site'] if active else [])
    rules=constraints(fields(6002,ps,['device.location']))
    rule=next(label for names,label in rules if 'device.location.physical_site' in names)
    assert ('physical_site [inactive]' in rule) != active
case=worksheet('6002','startup','--activity','3','--outcome','success','--destination','archive','--join-key','run')
assert all((r['activity_id'],r['outcome'],r['destination'],r['join_key'])==('3','success','archive','run') for r in case.values())
print('PASS worksheet nested, inactive and unexpanded alternatives and case context')
if len(sys.argv)>1:
    def compiled(*args):
        return json.loads(subprocess.check_output([sys.executable,str(scripts/'inspect_ocsf.py'),
            sys.argv[1],'application_lifecycle','--version','1.10.0',*args]))['nodes']
    assert 'device' not in compiled()['classes/application_lifecycle']['fields']
    result=compiled('--profile','host','--object','device')
    assert result['objects/device']['fields']['type_id']['requirement']=='required'
    assert 'hostname' in result['objects/device']['constraints']['at_least_one']
    print('PASS compiled 1.10.0 lifecycle inspector')
flow=fields(4001)['']
assert set(flow['constraints']['at_least_one'])=={'src_endpoint','dst_endpoint'}
assert caption(flow['fields']['initiator_id']['enum']['2'])=='Destination Endpoint'
auth=fields(3002)['']
assert auth['fields']['src_endpoint']['requirement']=='recommended'
assert auth['fields']['user']['requirement']=='required'
assert set(auth['constraints']['at_least_one'])=={'service','dst_endpoint'}
assert fields(4002)['']['fields']['src_endpoint']['from']=='network'
print('PASS class-specific endpoint roles and requirements')
for uid in (4001,4002):
    assert fields(uid)['']['fields']['network_observation_point']['requirement']=='optional'
for uid in (3002,6003):
    assert 'network_observation_point' not in schema['classes'][str(uid)]['attributes']

# Keep the app glossary's explicit OCSF examples tied to real class paths.
import re
examples=re.findall(r'^\| (\d+) [^|]+\| `([\w.]+)` \|', (ref/'ocsf-contract.md').read_text(),re.M)
assert len(examples)>=9
for uid,path in examples:
    parent,_,leaf=path.rpartition('.')
    assert leaf in fields(uid,paths=[parent] if parent else [])[parent]['fields']
print('PASS application glossary class paths')
