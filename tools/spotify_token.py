"""Token Spotify separato per il banco di prova (il telefono tiene il suo).
1) python3 -I tools/spotify_token.py link CLIENT_ID   -> stampa il link da aprire e approvare sul telefono
2) python3 -I tools/spotify_token.py scambia /percorso/enhance-log   -> legge il codice dal registro e salva il token
Il token resta fuori dal repository, in ~/.enhance-test/spotify.json (lo legge tools/e2e.py)."""
import base64, glob, hashlib, json, os, re, secrets, sys, urllib.parse, urllib.request

DIR = os.path.expanduser('~/.enhance-test'); os.makedirs(DIR, exist_ok=True)
PKCE, TOK = os.path.join(DIR, 'pkce.json'), os.path.join(DIR, 'spotify.json')
REDIRECT = 'https://trixma-wave.github.io/enhance/'
here = os.path.dirname(os.path.abspath(__file__))

if sys.argv[1] == 'link':
    cid = sys.argv[2]
    scopes = re.search(r"const SCOPES = '([^']+)'", open(os.path.join(here, '..', 'index.html')).read()).group(1)
    verifier = secrets.token_urlsafe(64)[:64]; state = 'prova' + secrets.token_hex(6)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
    json.dump({'cid': cid, 'verifier': verifier, 'state': state}, open(PKCE, 'w'))
    print('https://accounts.spotify.com/authorize?' + urllib.parse.urlencode({'response_type': 'code', 'client_id': cid, 'scope': scopes,
          'code_challenge_method': 'S256', 'code_challenge': challenge, 'redirect_uri': REDIRECT, 'state': state}))
else:
    pk = json.load(open(PKCE)); code = None
    for f in sorted(glob.glob(os.path.join(sys.argv[2], 'log', '*.jsonl'))):
        for line in open(f, encoding='utf-8'):
            if pk['state'] in line: code = json.loads(line).get('spotify_code')
    if not code: sys.exit('Codice non ancora nel registro.')
    data = urllib.parse.urlencode({'grant_type': 'authorization_code', 'code': code, 'redirect_uri': REDIRECT,
                                   'client_id': pk['cid'], 'code_verifier': pk['verifier']}).encode()
    d = json.load(urllib.request.urlopen(urllib.request.Request('https://accounts.spotify.com/api/token', data,
                                         {'Content-Type': 'application/x-www-form-urlencoded'})))
    import time
    json.dump({'access': d['access_token'], 'refresh': d['refresh_token'], 'exp': int(time.time() * 1000) + (d['expires_in'] - 60) * 1000, 'cid': pk['cid']}, open(TOK, 'w'))
    os.chmod(TOK, 0o600); os.remove(PKCE); print('Token salvato.')
