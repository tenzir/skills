"""Generate a reusable field contract for an OCSF class and selected paths."""
import argparse
import csv
import sys
from coverage import VERSION, fields


def qualify(parent, name):
    return '.'.join(filter(None, (parent, name)))


def constraints(nodes):
    rules = []
    for parent, node in nodes.items():
        for kind, alternatives in node['constraints'].items():
            paths = [qualify(parent, item) for item in alternatives]
            labels = []
            for path in paths:
                prefix = ''
                label = path
                for part in path.split('.'):
                    if prefix not in nodes:
                        label += ' [unexpanded]'
                        break
                    if part not in nodes[prefix]['fields']:
                        label += ' [inactive]'
                        break
                    prefix = qualify(prefix, part)
                labels.append(label)
            rules.append((paths, kind + '(' + ','.join(labels) + ')'))
    return rules


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('uid')
    p.add_argument('stage')
    p.add_argument('--activity', help='OCSF activity ID')
    for option in ['outcome', 'destination', 'join-key', 'entry-point', 'contract']:
        p.add_argument('--' + option)
    for option in ['profile', 'expand']:
        p.add_argument('--' + option, action='append', default=[])
    a = p.parse_args()
    try:
        nodes = fields(a.uid, a.profile, ['metadata.product', *a.expand])
    except (KeyError, ValueError) as err:
        p.error(f'invalid class, profile or object path: {err}')
    if a.activity is not None and a.activity not in nodes['']['fields']['activity_id']['enum']:
        p.error('invalid activity ID')
    rules = constraints(nodes)
    columns = ('schema_version class stage profiles path requirement_in_parent alternatives object_type expanded '
               'deprecated native_field producer lifetime trust privacy investigation_need '
               'evidence_status sample_or_gap activity_id outcome destination join_key meaning '
               'condition quality entry_point contract').split()
    w = csv.DictWriter(sys.stdout, fieldnames=columns)
    w.writeheader()
    for parent, node in nodes.items():
        for name, t in node['fields'].items():
            path = qualify(parent, name)
            choices = ' '.join(label for paths, label in rules
                               if any(v == path or v.startswith(path + '.') for v in paths))
            w.writerow({'schema_version': VERSION, 'class': a.uid, 'stage': a.stage, 'profiles': ' '.join(a.profile),
                        'path': path, 'requirement_in_parent': t.get('requirement'),
                        'alternatives': choices, 'object_type': t.get('object'),
                        'expanded': ('yes' if path in nodes else 'no') if 'object' in t else '',
                        'deprecated': bool(t.get('deprecated')), 'evidence_status': 'unverified',
                        'activity_id': a.activity, 'outcome': a.outcome, 'destination': a.destination,
                        'join_key': a.join_key, 'entry_point': a.entry_point, 'contract': a.contract})


if __name__ == '__main__':
    main()
