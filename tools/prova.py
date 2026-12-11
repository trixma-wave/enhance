"""Prova guidata di Enhance: manda una frase all'app aperta con ?prova e LIVE acceso, poi stampa il registro del turno.
Uso: python3 -I tools/prova.py /percorso/enhance /percorso/enhance-log "frase"
La frase va in prova.txt sul ramo «prova» del repository dell'app; l'app lo legge ogni 3 s, manda la frase a Gemini
come se l'avesse detta l'utente e, finito il turno, invia il registro. Si legge il risultato e si decide la frase dopo."""
import subprocess, sys, time

app, log, frase = sys.argv[1], sys.argv[2], sys.argv[3]
git = lambda d, *a, inp=None: subprocess.run(['git', '-C', d, *a], input=inp, capture_output=True, text=True)

t0 = time.strftime('%H:%M')
git(app, 'fetch', '--depth=1', 'origin', '+prova:refs/remotes/origin/prova')
parent = git(app, 'rev-parse', '--verify', '-q', 'refs/remotes/origin/prova').stdout.strip()
blob = git(app, 'hash-object', '-w', '--stdin', inp=frase + '\n').stdout.strip()
tree = git(app, 'mktree', inp=f'100644 blob {blob}\tprova.txt\n').stdout.strip()
commit = git(app, 'commit-tree', tree, *(['-p', parent] if parent else []), '-m', 'prova: ' + frase).stdout.strip()
r = git(app, 'push', 'origin', f'{commit}:refs/heads/prova')
if r.returncode: sys.exit('push non riuscito: ' + r.stderr.strip()[-300:])

for _ in range(15):
    time.sleep(8)
    git(log, 'fetch', '--depth=1', 'origin', 'main'); git(log, 'reset', '-q', '--hard', 'FETCH_HEAD')
    out = subprocess.run([sys.executable, '-I', app + '/tools/log.py', log, '--since', t0], capture_output=True, text=True).stdout
    if f'«{frase}»' in out:
        print(out.rstrip()); break
else:
    sys.exit("Nessun turno nel registro dopo 2 minuti: l'app è aperta con ?prova e LIVE acceso?")
