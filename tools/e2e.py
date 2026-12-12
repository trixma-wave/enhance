"""Enhance end-to-end test: fake Gemini Live socket, fake Spotify/GitHub, fake mic, iPhone 13 mini viewport.
Usage: python3 -I tools/e2e.py index.html scenario.json /tmp/out   (with GEMINI_KEY set and "frasi" in the scenario: real Gemini, guided test; page path "index.html?prova")
Timings in "steps" count from the moment the socket opens (the voice gate opens it a moment after LIVE), so leave ~1 s of slack before "shots" and "end".
scenario.json: {"memoria": [...], "steps": [[ms, <server message>], ...], "shots": [ms, ...], "tap": [x, y], "end": ms}
Server messages are Gemini Live frames, e.g. {"serverContent":{"inputTranscription":{"text":"next"}}},
{"toolCall":{"functionCalls":[{"id":"c1","name":"pagina","args":{"verso":"avanti"}}]}}, {"serverContent":{"turnComplete":true}}.
Prints what the page sent back (setup, toolResponse, text), Spotify calls, pop-up/caption text, console errors."""
import time, asyncio, sys, json, os
from playwright.async_api import async_playwright

INIT = r"""
(() => {
  const SC = __SCENARIO__;
  const set = (k, v) => localStorage.setItem('lente.' + k, JSON.stringify(v));
  set('cid', 'testcid'); set('gkey', 'testkey'); set('ghRepo', 'trixma-wave/enhance-log'); set('ghTok', 'ghtest');
  set('tok', {access:'A', refresh:'R', exp:Date.now() + 3600e3});
  if (SC.memoria) set('memoria', SC.memoria);
  if (SC.gkey) set('gkey', SC.gkey);
  if (SC.tok){ set('tok', SC.tok); set('cid', SC.tok.cid); }
  const realFetch = window.fetch;
  const img = c => [{url:'https://i.example/' + c, width:300, height:300}];
  const albums = Array.from({length:20}, (_, i) => ({album:{id:'al'+i, uri:'spotify:album:al'+i, name:'Album '+(i+1), artists:[{name:'Artista '+(i+1)}], images:img(i)}}));
  const tracks = Array.from({length:20}, (_, i) => ({track:{id:'tr'+i, uri:'spotify:track:tr'+i, name:'Brano '+(i+1), artists:[{name:'Artista '+(i+1)}], album:{name:'Album', images:img(i)}, duration_ms:200000}}));
  window.__calls = []; window.__sent = [];
  window.fetch = async (url, opt = {}) => {
    url = String(url); const m = (opt.method || 'GET').toUpperCase();
    const J = (o, s = 200) => new Response(JSON.stringify(o), {status:s, headers:{'Content-Type':'application/json'}});
    if (SC.tok && /spotify\.com/.test(url)){ window.__calls.push(m + ' ' + url.replace('https://api.spotify.com/v1', '')); return realFetch(url, opt); }
    if (!url.includes('api.github.com')) window.__calls.push(m + ' ' + url.replace('https://api.spotify.com/v1', ''));
    if (url.includes('contents/prova.txt')) return window.__prova ? J(window.__prova) : new Response('{}', {status:404});
    const mock = (SC.spotify || {});
    for (const k of Object.keys(mock)) if (url.includes(k)) return J(mock[k]);
    if (url.includes('api.github.com')) return m === 'GET' ? new Response('{}', {status:404}) : J({content:{sha:'x'}}, 201);
    if (url.includes('/me/albums')) return J({items:albums});
    if (url.includes('/me/tracks')) return J({items:tracks});
    if (url.includes('/me/player/currently-playing')) return J({is_playing:true, item:{name:'Brano 2', uri:'spotify:track:tr1', artists:[{name:'Artista 2'}], album:{name:'Album', images:img(1)}}});
    if (url.includes('/me/player')) return new Response(null, {status:204});
    return J({});
  };
  class FakeWS {
    constructor(u){ this.url = u; this.readyState = 0; setTimeout(() => { this.readyState = 1; this.onopen && this.onopen(); }, 50); }
    send(msg){ const o = JSON.parse(msg); if (!o.realtimeInput || !o.realtimeInput.audio) window.__sent.push(o);
      if (o.setup && !window.__played){ window.__played = true; setTimeout(() => this._in({setupComplete:{}}), 30);
        for (const [ms, frame] of SC.steps || []) setTimeout(() => this._in(frame), ms); } }
    _in(o){ this.onmessage && this.onmessage({data:JSON.stringify(o)}); }
    close(){ this.readyState = 3; this.onclose && this.onclose({code:1000, reason:''}); }
  }
  if (!SC.gkey) window.WebSocket = FakeWS;
})();
"""
SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300"><rect width="300" height="300" fill="#b44"/><circle cx="150" cy="150" r="80" fill="#fd4"/></svg>'

async def main(path, scen_path, out):
    sc = json.load(open(scen_path))
    if os.environ.get('GEMINI_KEY'): sc['gkey'] = os.environ['GEMINI_KEY']
    TOKF = os.path.expanduser('~/.enhance-test/spotify.json')
    if sc.get('gkey') and os.path.exists(TOKF): sc['tok'] = json.load(open(TOKF))  # Spotify vero, token separato (tools/spotify_token.py)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--autoplay-policy=no-user-gesture-required'])
        ctx = await b.new_context(viewport={'width':375, 'height':812}, device_scale_factor=2, ignore_https_errors=bool(sc.get('gkey')))
        await ctx.grant_permissions(['microphone'])
        pg = await ctx.new_page(); errs = []
        pg.on('console', lambda m: m.type == 'error' and errs.append('CONSOLE: ' + m.text))
        pg.on('pageerror', lambda e: errs.append('PAGEERROR: ' + str(e)))
        await pg.add_init_script(INIT.replace('__SCENARIO__', json.dumps(sc)))
        await pg.route(lambda u: 'i.example' in u, lambda r: r.fulfill(status=200, content_type='image/svg+xml', body=SVG))
        await pg.route('https://cdnjs.cloudflare.com/**', lambda r: r.fulfill(status=200, content_type='application/javascript',
            body='window.html2canvas = async () => document.createElement("canvas");'))
        await pg.goto('file://' + os.path.abspath(path)); await pg.wait_for_timeout(500)
        await pg.click(sc.get('start', '#arm')); t = 0
        seen = 0
        for i, f in enumerate(sc.get('frasi', [])):
            await pg.evaluate('f => { window.__prova = {sha:"s" + Date.now(), content:btoa(unescape(encodeURIComponent(f)))}; }', f)
            last, n0, t0 = time.time(), 0, time.time()
            while time.time() - t0 < 45:
                await pg.wait_for_timeout(500)
                n = len(json.loads(await pg.evaluate("localStorage.getItem('lente.journal') || '[]'")))
                if n != n0: n0, last = n, time.time()
                if time.time() - t0 > 4 and time.time() - last > 6: break
            await pg.screenshot(path=f'{out}_frase{i + 1}.png')
            for e in json.loads(await pg.evaluate("localStorage.getItem('lente.journal') || '[]'")):
                if e.get('id', 0) > seen and e.get('tipo') not in ('microfono',):
                    seen = e['id']; print(e['t'][11:], e['tipo'], json.dumps({k: v for k, v in e.items() if k not in ('id', 't', 'tipo')}, ensure_ascii=False)[:400])
            print('SHOT', f'{out}_frase{i + 1}.png')
        for ms in sorted(sc.get('shots', [])):
            await pg.wait_for_timeout(ms - t); t = ms
            await pg.screenshot(path=f'{out}_{ms}.png'); print('SHOT', f'{out}_{ms}.png')
        if sc.get('tap'):
            n0 = len(await pg.evaluate('window.__sent')); await pg.mouse.click(*sc['tap']); await pg.wait_for_timeout(300)
            print('TAP sent:', len(await pg.evaluate('window.__sent')) - n0)
        await pg.wait_for_timeout(max(0, sc.get('end', 5000) - t))
        print('VERSION:', await pg.inner_text('#verTop'))
        print('POPUP:', await pg.evaluate("[document.getElementById('answer').className, document.getElementById('ansText').textContent]"))
        print('CAPTION:', await pg.inner_text('#caption'))
        print('SCREEN:', await pg.evaluate('JSON.stringify(screenState())'))
        print('MEMORIA:', await pg.evaluate("localStorage.getItem('lente.memoria')"))
        for s in await pg.evaluate('window.__sent'):
            k = list(s.keys())[0]
            print('SENT', k, '' if k == 'setup' else json.dumps(s, ensure_ascii=False)[:300])
        print('SPOTIFY:', await pg.evaluate('window.__calls'))
        if sc.get('tok'):  # Spotify può rinnovare il token: salva quello nuovo per la prossima prova
            nt = json.loads(await pg.evaluate("localStorage.getItem('lente.tok')")); nt['cid'] = sc['tok']['cid']; json.dump(nt, open(TOKF, 'w'))
        print('\n'.join(errs) or 'no console errors')
        await b.close()

asyncio.run(main(*sys.argv[1:4]))
