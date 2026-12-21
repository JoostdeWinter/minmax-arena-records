"""Back up the MinMax Arena records of one holder that beat the Packomania tables.

Usage:  python3 backup_packomania.py ["Holder name"]

The script reads the live Arena data and the live Packomania tables and rebuilds the folder
`packomania/`: one JSON file per record, `index.csv`, and `README.md`.
Each record passes the credit check in credits.py: refinements of another player's packing are left out.
"""
import collections
import csv
import datetime
import html
import json
import os
import re
import sys
import urllib.request

from credits import credit, MIN_STEP
from decimal import Decimal, getcontext

getcontext().prec = 50
HOLDER = sys.argv[1] if len(sys.argv) > 1 else 'Joost de Winter'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'packomania')
ARENA = 'https://minmaxarena.com'

# Arena problem code -> (folder, family name, Packomania table key)
FAMILIES = {
    'P12': ('circles-in-2to1-rectangle', 'Equal circles in a 2:1 rectangle', 'crc'),
    'P13': ('circles-radii-1-to-n-in-square', 'Circles of radius 1, 2, ..., n in a square', 'csqn'),
    'P06': ('circles-radii-1-to-n-in-circle', 'Circles of radius 1, 2, ..., n in a circle', 'ccin'),
    'P82': ('circles-in-regular-polygons', 'Equal circles in a regular pentagon, hexagon or octagon', None),
}
POLYGONS = {5: ('cpt', 'pentagon'), 6: ('chx', 'hexagon'), 8: ('coc', 'octagon')}
TABLES = {
    'crc': 'https://www.packomania.com/crc_500/crc.html',
    'csqn': 'https://www.packomania.com/csqn/csqn.html',
    'ccin': 'https://www.packomania.com/ccin/ccin.html',
    'cpt': 'https://www.packomania.com/cpt/cpt.html',
    'chx': 'https://www.packomania.com/chx/chx.html',
    'coc': 'https://www.packomania.com/coc/coc.html',
}


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def read_table(url):
    """Return ({n: (radius, ratio)}, last update) of a Packomania table."""
    text = fetch(url).decode('latin-1', 'replace')
    rows = {}
    for match in re.finditer(r'(?is)<tr[^>]*>((?:(?!</tr>).)*?)</tr>', text):
        cells = [html.unescape(re.sub(r'<[^>]+>', '', c)).strip() for c in re.findall(r'(?is)<td[^>]*>(.*?)</td>', match.group(1))]
        if len(cells) >= 4 and re.fullmatch(r'\d+', cells[0]) and re.fullmatch(r'[\d.]+', cells[1]) and re.fullmatch(r'[\d.]+', cells[2]):
            rows[int(cells[0])] = (cells[1], cells[2])
    update = re.search(r'Last update:\s*([0-9A-Za-z-]+)', re.sub(r'<[^>]+>', ' ', text))
    return rows, update.group(1) if update else ''


with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'found_with.json'), encoding='utf-8') as handle:
    FOUND_WITH = json.load(handle)


def main():
    problems = {p['code']: p for p in json.loads(fetch(ARENA + '/api/problems'))['problems']}
    tables = {key: read_table(url) for key, url in TABLES.items()}
    index, snapshot, previous, live, excluded = [], '', {}, {}, []
    for code, (folder, family, key) in FAMILIES.items():
        problem = problems[code]
        data = json.loads(fetch(f"{ARENA}/data/{problem['slug']}.json"))
        snapshot = max(snapshot, data.get('generatedAt') or '')
        target = os.path.join(OUT, folder)
        os.makedirs(target, exist_ok=True)
        for old in os.listdir(target):
            if old.endswith('.json'):
                with open(os.path.join(target, old), encoding='utf-8') as handle:
                    previous[(folder, old)] = json.load(handle)
                os.remove(os.path.join(target, old))
        for inst in data['instances']:
            live[inst['instanceId']] = (inst, data.get('generatedAt'))
            holder = inst.get('holder')
            holder = holder.get('name') if isinstance(holder, dict) else holder
            if holder != HOLDER:
                continue
            numbers = [int(v) for v in re.findall(r'\d+', inst['name'])]
            if code == 'P82':
                sides, n = numbers
                if sides not in POLYGONS:
                    continue
                table_key, shape = POLYGONS[sides]
            else:
                n, table_key, shape = numbers[0], key, ''
            rows, last_update = tables[table_key]
            if n not in rows:
                continue
            radius, ratio = rows[n]
            if code == 'P12':      # Packomania uses a 1 x 0.5 rectangle, the Arena a 2 x 1 rectangle
                reference, table_value, column = 2 * Decimal(radius), radius, 'radius (1 x 0.5 rectangle), doubled'
            elif code == 'P82':
                reference, table_value, column = Decimal(radius), radius, 'radius'
            else:
                reference, table_value, column = Decimal(ratio), ratio, 'ratio'
            mine = Decimal(inst['scoreDisplay'])
            gain = mine - reference if inst['objective'] == 'maximize' else reference - mine
            if gain <= 0:
                continue
            relative = gain / reference
            arena_url = f"{ARENA}/en/problems/{problem['slug']}/{inst['instanceId']}"
            info = credit(arena_url, HOLDER, mine, reference, inst['objective'] == 'maximize')
            if info is None or not info['kept']:
                excluded.append((inst['instanceId'], info))
                continue
            found_with = FOUND_WITH.get(f"{inst['instanceId']} {inst['scoreDisplay']}", '')
            record = {
                'instance_id': inst['instanceId'], 'problem_code': code, 'problem': problem.get('titleEn'), 'family': family,
                'parameters': inst.get('parameters'), 'objective': inst['objective'], 'score_label': problem.get('scoreLabelEn'),
                'my_value': inst['scoreDisplay'],
                'packomania': {'value_in_arena_units': str(reference), 'table_value': table_value, 'table_column': column,
                               'url': TABLES[table_key], 'table_last_update': last_update, 'arena_reference': inst.get('knownBest')},
                'gain': str(gain), 'relative_gain': f'{float(relative):.3e}',
                'arena': {'holder': holder, 'recorded_at_utc': inst.get('recordedAt'), 'method': inst.get('method'),
                          'record_status': inst.get('recordStatus'), 'url': arena_url, 'snapshot_utc': data.get('generatedAt')},
                'credit': info,
                **({'found_with': found_with} if found_with else {}),
                'answer': inst.get('answer'),
            }
            name = os.path.join(folder, inst['instanceId'] + '.json')
            previous.pop((folder, inst['instanceId'] + '.json'), None)
            with open(os.path.join(OUT, name), 'w', encoding='utf-8') as handle:
                json.dump(record, handle, indent=1, ensure_ascii=False)
            index.append({
                'family': family, 'shape': shape, 'n': n, 'instance_id': inst['instanceId'], 'objective': inst['objective'],
                'my_value': inst['scoreDisplay'], 'packomania_value': str(reference.normalize()), 'gain': f'{float(gain):.3e}',
                'relative_gain_percent': f'{float(relative) * 100:.5f}', 'recorded_at_utc': inst.get('recordedAt'),
                'method': inst.get('method'), 'first_to_beat_packomania': info['first_to_beat_reference'],
                'previous_holder': info['previous_holder'], 'own_step_relative': info['own_step_relative'],
                'found_with': found_with, 'arena_url': arena_url, 'packomania_url': TABLES[table_key],
                'file': 'packomania/' + name.replace(os.sep, '/'),
            })
    order = {family: k for k, (_, family, _) in enumerate(FAMILIES.values())}
    index.sort(key=lambda r: (order[r['family']], r['shape'], r['n']))
    with open(os.path.join(OUT, 'index.csv'), 'w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(index[0].keys()))
        writer.writeheader()
        writer.writerows(index)

    counts = collections.Counter((r['family'], r['shape']) for r in index)
    dates = sorted(r['recorded_at_utc'] for r in index)
    lines = [
        '# Records that beat Packomania', '',
        f'MinMax Arena records held by {HOLDER} that are better than the value in the Packomania tables of Eckard Specht.', '',
        f'- Arena data: snapshot of {snapshot} (UTC).',
        f'- Records: {len(index)}, recorded on the Arena between {dates[0][:10]} and {dates[-1][:10]}.',
        f'- Written on {datetime.date.today().isoformat()}.', '',
        '| Family | Shape | Records | Packomania table, last update |', '|---|---|---:|---|',
    ]
    for (family, shape), count in counts.items():
        key = {v[1]: v[0] for v in POLYGONS.values()}.get(shape) or next(k for _, f, k in FAMILIES.values() if f == family)
        lines.append(f'| {family} | {shape} | {count} | [{key}]({TABLES[key]}), {tables[key][1]} |')
    lines += [
        '', '## Files', '',
        '- `index.csv` has one row per record: family, shape, n, instance, objective, my value, the Packomania value, the gain,',
        '  the relative gain in percent, the time the Arena recorded it (UTC), the method label, both links and the file name.',
        '- Each family has a folder with one JSON file per record. A file holds the answer as submitted to the Arena (coordinates),',
        '  the Packomania reference, the gain and the time of recording.', '',
        '## Notes', '',
        '- `recorded_at_utc` is the time at which the Arena accepted the current record. A later, better record on the same instance replaces an earlier one.',
        '- Values use the units of the Arena. For the 2:1 rectangle the Packomania radius (1 x 0.5 rectangle) is doubled.',
        '- The Arena checks every answer with exact arithmetic on nine decimals.',
        '- `first_to_beat_packomania` names the player who first beat the Packomania value on the Arena.',
        '  Where this is another player, that player found the first packing better than Packomania, and my record improves on it.',
        '- `previous_holder` is the player who held the record before me, and `own_step_relative` is my improvement on that value.',
        f'- A record is left out when it beats Packomania by less than {MIN_STEP} (relative), or when another player first beat Packomania and my own step is below {MIN_STEP}: such records refine another packing.',
        '- `found_with` names the AI model that ran the search, where this is recorded in `found_with.json` in the folder above.',
        '- `python3 backup_packomania.py` in the folder above rebuilds this folder from the live data.', '',
    ]
    with open(os.path.join(OUT, 'README.md'), 'w', encoding='utf-8') as handle:
        handle.write('\n'.join(lines))
    print(f'{len(index)} records written to {OUT}; {len(excluded)} left out')
    for iid, info in excluded:
        print('  left out', iid, info and info['own_step_relative'])
    for (family, shape), count in counts.items():
        print(f'  {count:3d}  {family} {shape}')


if __name__ == '__main__':
    main()
