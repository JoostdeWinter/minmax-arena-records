"""Back up the MinMax Arena records of one holder that beat Erich Friedman's Packing Center.

Usage:  python3 backup_friedman.py ["Holder name"]

The script reads the live Arena data and keeps every record of the holder whose Arena reference
is a Friedman page and which the Arena marks as ahead of that reference. It rebuilds the folder
`friedman/`: one JSON file per record, `index.csv`, and `README.md`.
Each record passes the credit check in credits.py: refinements of another player's packing are left out.
The folder `friedman/credited/` (entries credited on the Packing Center itself) is kept as it is.
"""
import csv
import datetime
import json
import re
from decimal import Decimal
import os
import sys
import urllib.request

from credits import credit, MIN_STEP

HOLDER = sys.argv[1] if len(sys.argv) > 1 else 'Joost de Winter'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'friedman')
ARENA = 'https://minmaxarena.com'
# Friedman pages that changed after the Arena stored its reference:
# instance id -> (value on his current page, address of that page)
LIVE_REFERENCE = {
    'p96-n11-v1': ('40.97498', 'https://erich-friedman.github.io/packing/conLinsqu/'),
}


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def main():
    problems = json.loads(fetch(ARENA + '/api/problems'))['problems']
    os.makedirs(OUT, exist_ok=True)
    for old in os.listdir(OUT):
        if old.endswith('.json'):
            os.remove(os.path.join(OUT, old))
    index, snapshot, excluded = [], '', []
    for problem in problems:
        try:
            data = json.loads(fetch(f"{ARENA}/data/{problem['slug']}.json"))
        except Exception as error:
            print('skipped', problem['code'], error)
            continue
        snapshot = max(snapshot, data.get('generatedAt') or '')
        for inst in data['instances']:
            holder = inst.get('holder')
            holder = holder.get('name') if isinstance(holder, dict) else holder
            reference = inst.get('knownBest') or {}
            if holder != HOLDER or 'erich-friedman' not in (reference.get('url') or '') or inst.get('recordStatus') != 'ahead':
                continue
            arena_url = f"{ARENA}/en/problems/{problem['slug']}/{inst['instanceId']}"
            value = Decimal(inst['scoreDisplay'])
            ref_display, ref_url = LIVE_REFERENCE.get(inst['instanceId'], (reference.get('display'), reference.get('url')))
            ref_value = Decimal(re.search(r'-?[0-9.]+', ref_display or '0').group(0))
            info = credit(arena_url, HOLDER, value, ref_value, inst['objective'] == 'maximize')
            if info is None or not info['kept']:
                excluded.append((inst['instanceId'], info))
                continue
            record = {
                'instance_id': inst['instanceId'], 'problem_code': problem['code'], 'problem': problem.get('titleEn'),
                'parameters': inst.get('parameters'), 'objective': inst['objective'], 'score_label': problem.get('scoreLabelEn'),
                'my_value': inst['scoreDisplay'],
                'friedman': {'value': ref_display, 'url': ref_url, 'arena_reference': reference},
                'arena': {'holder': holder, 'recorded_at_utc': inst.get('recordedAt'), 'method': inst.get('method'),
                          'record_status': inst.get('recordStatus'), 'url': arena_url, 'snapshot_utc': data.get('generatedAt')},
                'credit': info,
                'answer': inst.get('answer'),
            }
            name = inst['instanceId'] + '.json'
            with open(os.path.join(OUT, name), 'w', encoding='utf-8') as handle:
                json.dump(record, handle, indent=1, ensure_ascii=False)
            index.append({
                'problem': problem.get('titleEn'), 'n': (inst.get('parameters') or {}).get('n'), 'instance_id': inst['instanceId'],
                'objective': inst['objective'], 'my_value': inst['scoreDisplay'], 'friedman_value': ref_display,
                'recorded_at_utc': inst.get('recordedAt'), 'method': inst.get('method'),
                'first_to_beat_friedman': info['first_to_beat_reference'], 'previous_holder': info['previous_holder'],
                'own_step_relative': info['own_step_relative'], 'arena_url': arena_url,
                'friedman_url': ref_url, 'file': 'friedman/' + name,
            })
    index.sort(key=lambda r: (r['problem'], r['n'] or 0))
    if index:
        with open(os.path.join(OUT, 'index.csv'), 'w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=list(index[0].keys()))
            writer.writeheader()
            writer.writerows(index)
    lines = [
        '# Records that beat Friedman', '',
        f"MinMax Arena records held by {HOLDER} that are better than the value on Erich Friedman's Packing Center.", '',
        f'- Arena data: snapshot of {snapshot} (UTC).',
        f'- Records: {len(index)}.',
        f'- Written on {datetime.date.today().isoformat()}.', '',
        '| Problem | n | My value | Friedman | First to beat Friedman | Recorded (UTC) |', '|---|---:|---:|---:|---|---|',
    ]
    for row in index:
        lines.append(f"| [{row['problem']}]({row['arena_url']}) | {row['n']} | {row['my_value']} | "
                     f"[{row['friedman_value']}]({row['friedman_url']}) | {row['first_to_beat_friedman']} | {(row['recorded_at_utc'] or '')[:10]} |")
    lines += [
        '', '## Notes', '',
        "- A record is included when the Arena's reference for the instance is a Friedman page and the Arena marks the record as ahead of it.",
        '- Each JSON file holds the answer as submitted to the Arena (the construction), the Friedman value and the time of recording.',
        '- The column First to beat Friedman names the player who first beat the Friedman value on the Arena.',
        f'- A record is left out when it beats Friedman by less than {MIN_STEP} (relative), or when another player first beat Friedman and my own step over the previous holder is below {MIN_STEP}.',
        "- Where Friedman's page changed after the Arena stored its reference, the table gives the value and address of his current page (`LIVE_REFERENCE` in the script).",
        '- `python3 backup_friedman.py` in the folder above rebuilds this folder from the live data.', '',
    ]
    with open(os.path.join(OUT, 'README.md'), 'w', encoding='utf-8') as handle:
        handle.write('\n'.join(lines))
    print(f'{len(index)} records written to {OUT}; {len(excluded)} left out')
    for iid, info in excluded:
        print('  left out', iid, info and info['own_step_relative'])


if __name__ == '__main__':
    main()
