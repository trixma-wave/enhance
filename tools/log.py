"""Read Enhance's journal from a clone of the private repo trixma-wave/enhance-log.
Usage: python3 -I tools/log.py /path/to/enhance-log [--since HH:MM] [--day YYYY-MM-DD] [--all]
Dedupes re-appended lines by id; prints one compact line per entry (turns show what was heard, actions, model text)."""
import json, sys, os, glob
repo = sys.argv[1]; args = sys.argv[2:]
since = args[args.index('--since') + 1] if '--since' in args else ''
days = sorted(glob.glob(os.path.join(repo, 'log', '*.jsonl')))
day = args[args.index('--day') + 1] if '--day' in args else (os.path.basename(days[-1])[:-6] if days else '')
seen, rows = set(), []
for line in open(os.path.join(repo, 'log', day + '.jsonl'), encoding='utf-8'):
    try: e = json.loads(line)
    except Exception: continue
    k = e.get('id', line)
    if k in seen: continue
    seen.add(k); rows.append(e)
rows.sort(key=lambda e: (e.get('t', ''), e.get('id', 0)))
quiet = {'microfono'} if '--all' not in args else set()
for e in rows:
    t = e.get('t', '')[11:19]
    if since and t[:5] < since: continue
    if e.get('tipo') in quiet: continue
    if e.get('tipo') == 'turno':
        acts = '; '.join(f"{a.get('nome')}({json.dumps(a.get('args', {}), ensure_ascii=False)[:120]})→{str(a.get('esito'))[:60]}" for a in e.get('azioni', []))
        print(f"{t} #{e.get('id')} «{e.get('detto', '')}» {acts or '(nessuna azione)'}"
              + (f" | modello: {e['modello_ha_detto'][:120]}" if e.get('modello_ha_detto') else '')
              + (f" | schermo: {e.get('schermo', {}).get('titolo', '')} {e.get('schermo', {}).get('hud', '')}" if e.get('schermo') else '')
              + (f" | {e['screenshot']}" if e.get('screenshot') else ''))
    else:
        print(f"{t} #{e.get('id')} {e.get('tipo')} " + json.dumps({k: v for k, v in e.items() if k not in ('id', 't', 'tipo')}, ensure_ascii=False)[:200])
