"""Credit check for an Arena record, from the record history on its Arena page.

A record is kept when the holder first beat the external reference (Packomania or Friedman),
or when the holder's own step improves on the previous holder's value by at least MIN_STEP (relative).
The record must also beat the reference itself by at least MIN_STEP (relative).
A small refinement of another player's packing, or of the reference packing, is left out.
"""
import html
import re
import urllib.request
from decimal import Decimal

MIN_STEP = Decimal('1e-6')


def _fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode('utf-8', 'replace')


def history(arena_url):
    """Return the record history, oldest first: list of dicts with who, method, before, after, at."""
    text = _fetch(arena_url)
    start = text.find('Record history (')
    if start < 0:
        return []
    part = text[start:start + 40000].split('</section>')[0]
    part = re.sub(r'<time[^>]*dateTime="([^"]+)"[^>]*>', r'|@\1|', part)
    part = html.unescape(re.sub(r'<[^>]+>', '|', part))
    cells = [c.strip() for c in part.split('|') if c.strip()]
    entries, i = [], 1
    while i + 5 < len(cells):
        if cells[i + 3] == '→' and cells[i + 5].startswith('@'):
            entries.append({'who': cells[i], 'method': cells[i + 1], 'before': cells[i + 2],
                            'after': cells[i + 4], 'at': cells[i + 5][1:]})
            i += 6
        else:
            i += 1
    return entries[::-1]


def credit(arena_url, holder, value, reference, maximize):
    """Credit information for the holder's current record, or None when the history is unavailable."""
    entries = history(arena_url)
    if not entries:
        return None
    better = (lambda a, b: a > b) if maximize else (lambda a, b: a < b)
    first = next((e for e in entries if better(Decimal(e['after']), reference)), None)
    own = [k for k, e in enumerate(entries) if e['who'] == holder]
    if not own:
        return None
    # the holder's current run of records: since the last entry by another player
    last_other = max((k for k, e in enumerate(entries) if e['who'] != holder), default=-1)
    run = [k for k in own if k > last_other] or own[-1:]
    start_value = Decimal(entries[run[0]]['before'])
    previous = entries[last_other]['who'] if last_other >= 0 else ''
    step = (value - start_value) if maximize else (start_value - value)
    step_relative = step / abs(value) if value else Decimal(0)
    margin = (value - reference) if maximize else (reference - value)
    margin_relative = margin / abs(reference) if reference else Decimal(0)
    return {
        'first_to_beat_reference': first['who'] if first else '',
        'first_to_beat_reference_at': first['at'] if first else '',
        'previous_holder': previous,
        'value_before_my_records': str(start_value),
        'own_step_relative': f'{float(step_relative):.2e}',
        'margin_over_reference_relative': f'{float(margin_relative):.2e}',
        'kept': margin_relative >= MIN_STEP and (step_relative >= MIN_STEP or (first is not None and first['who'] == holder)),
    }
