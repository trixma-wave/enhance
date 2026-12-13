# Stato di Enhance

Leggi questo file all'avvio di ogni sessione di lavoro.
Prima di chiudere la sessione, o quando Valerio dice che apre una chat nuova, aggiornalo e fai push su main:
stato attuale, decisioni nuove, problemi aperti, prossimo passo, una riga nello storico.
Tienilo sotto le 150 righe: riassumi le sessioni vecchie invece di accumularle.
Niente chiavi, token o dati personali: il repository è pubblico.

## Stato attuale (13 dic 2026, v33)

- Tutta l'app sta in `index.html` (GitHub Pages: https://trixma-wave.github.io/enhance/), pensata per iPhone 13 mini.
- Modello: `gemini-3.8-live`. Niente modello di riserva (v31): `gemini-3.1-flash-live-preview` è stato spento il 17 nov 2026 e Google indica come sostituto proprio `gemini-3.8-live`. A quota finita l'app lo dice e si spegne.
- Microfono sempre acceso con rilevatore di voce locale e pre-buffer: la sessione Gemini si apre quando parli e si chiude dopo 15 s di silenzio.
- Strumenti dell'agente, tutti generici: `spotify` (Web API completa), `mostra`, `pagina`, `evidenzia`, `web`, `memoria`, `rispondi`, `voce`, `avvisa`.
- Una richiesta, un cambio di schermo: dopo il primo, `mostra` e `pagina` non ridisegnano (v27).
- Nessun dato legato all'account di Valerio nel codice: ognuno mette il proprio Client ID Spotify (v24).
- Radio MVP (v29, da provare sul telefono): lettore Spotify dentro la pagina (Web Playback SDK, dispositivo «Enhance», permesso `streaming` aggiunto: Valerio deve ricollegare Spotify). Lo strumento `voce` accende la voce del modello (audio Live) con un `ruolo` che l'app gli ricorda anche dopo una pausa (v33): parla sopra la musica del lettore nella pagina, che si abbassa, e riceve «[evento lettore]» quando parte un brano o la musica finisce. Gli eventi arrivano dal controllo di «in riproduzione» (ogni 3 s con la voce accesa), quindi valgono per qualsiasi dispositivo (v32). Provata il 13 dic dal PC: playlist anni 80, presentazione da DJ, e a ogni cambio brano il DJ presenta il pezzo nuovo. L'audio va al Fire Stick con AirPlay (ricevitore gratuito AirPlay Server, da F-Droid, sideload con Downloader).
- Il registro d'uso (turni, azioni, errori, screenshot) va da solo nel repository privato `trixma-wave/enhance-log`.
- Strumenti di sviluppo: `tools/log.py` legge il registro; `tools/e2e.py` + scenario json fa il test end-to-end simulato.
- Prova guidata con l'app vera (v26): Valerio apre l'app con `?prova` e preme LIVE; `python3 -I tools/prova.py enhance enhance-log "frase"` scrive la frase nel ramo `prova`, l'app la esegue e il turno torna nel registro. L'app va lasciata in primo piano.
- Banco di prova sul PC Windows di Valerio (13 dic, il metodo migliore): browser integrato dell'app Claude, con chiave Gemini e Client ID inseriti da lui nelle impostazioni di Enhance e Spotify collegato. `tools/voce_finta.js` (eseguito nella pagina prima di ACCENDI) sostituisce il microfono con la sintesi vocale di Gemini: si prova tutta la catena a voce (rilevatore, trascrizione, strumenti) e si legge il registro locale. Limite: il browser integrato non ha Widevine, quindi la musica suona su un altro dispositivo Spotify (niente abbassamento della musica lì); per sentire la radio con il lettore nella pagina serve Chrome.
- Banco di prova in cloud (pronto, non usato): `GEMINI_KEY=… python3 -I tools/e2e.py "index.html?prova" scenario.json /tmp/out` con `"frasi"` nello scenario usa Gemini vero; con `~/.enhance-test/spotify.json` (da `tools/spotify_token.py`) usa Spotify vero con un token separato. Servono i domini consentiti in claude.ai (generativelanguage.googleapis.com, api.spotify.com, accounts.spotify.com, i.scdn.co, sdk.scdn.co) e la chiave Gemini dell'account secondario, che sta solo nell'ambiente di lavoro e va reincollata in una chat nuova.

## Regole decise

- Semplicità prima di tutto: ragiona come un umano e scegli la soluzione più semplice. La complessità porta bug e overfitting.
- Solo voce: niente tocco, niente campo di testo. Restano solo i tasti LIVE, ricarica e impostazioni, più il tasto RADIO (12 dic, voluto da Valerio): accende la radio chiedendola al modello e la spegne subito.
- Niente scorrimento: si cambia pagina a voce. Griglia 3x3, nove elementi per pagina. Niente parola di attivazione.
- Agisce in silenzio. La voce serve solo per i fallimenti (`avvisa`); le risposte vanno nel pop-up (`rispondi`). Eccezione: se Valerio chiede che parli (radio, racconto), il modello accende `voce`.
- Agente generalista: si corregge con principi generali, mai con regole su misura dell'ultima prova.
- Impara le preferenze con lo strumento `memoria`, che salva nel telefono. L'app deve restare semplice.
- Direzione prodotto: app generalista, e il prodotto è l'esperienza d'uso in stile cyberpunk (alla Blade Runner): schede visuali, ingrandire, selezionare.
- I segreti (chiave Gemini, token GitHub, token Spotify) stanno solo nelle impostazioni dell'app, mai in chat né nel repo.
- Radio: il DJ parla sopra la musica (scelta di Valerio, 12 dic), sapendo che la regola III.7 della Developer Policy Spotify vieta di sovrapporre audio ai brani: resta un uso privato con al massimo 5 utenti (lui e amici, ognuno con Premium e la propria chiave Gemini, aggiunti in User Management). Niente spot di marchi veri su Spotify. Il prodotto commerciale andrebbe su musica con licenza (web radio SIAE/SCF): vedi il business plan.

## Vincoli tecnici noti

- La ricerca Google nel Live, con la chiave gratuita, dà l'errore di quota 1011: non va aggiunta.
- Spotify in modalità sviluppo: /search restituisce al massimo 10 risultati e non ci sono raccomandazioni.
- Spotify: aggiungere tanti permessi insieme ha dato invalid_scope (10 dic). Ai 12 permessi di base la v29 aggiunge solo `streaming`: se dà invalid_scope, toglierlo.
- Su GitHub Pages niente account sviluppatore Apple: l'app resta una web app.

## Problemi aperti

1. Radio da provare sul telefono e in Chrome con il lettore nella pagina (abbassamento della musica): ricollegare Spotify (permesso `streaming`), poi «fammi una radio anni 80». Verificare che il lettore Enhance sia pronto (registro: `lettore pronto`), che la musica si abbassi mentre parla e che gli eventi del lettore funzionino. Se c'è invalid_scope, togliere `streaming`.
2. Con la radio in onda il microfono può sentire la voce del DJ e la musica dalla TV (non essenziale per l'MVP).
3. A volte il modello scrive testo spurio in altre lingue (per esempio bengalese, "mochila").
4. La frase di Valerio in basso sullo schermo viene sostituita dalla riga dell'azione (preferenza rispettata solo in parte).
5. Errore occasionale "Collegamento aperto in un'altra finestra" all'avvio.
6. Il README cita ancora la ricerca Google, che è stata tolta.

Prossimo passo: punto 1.

## Storico

- 10 dic: nasce l'app ("Lente", poi "Esper", poi "Enhance"). In giornata: registro d'uso con invio automatico, pagine senza scroll, niente parola di attivazione, agente generalista con strumenti generici, sessioni Gemini solo mentre parli, passaggio automatico di modello quando finisce la quota, tolta la ricerca Google (quota 1011), permessi Spotify riportati a quelli funzionanti, niente ridisegni a raffica, solo voce con risposte nel pop-up, niente comandi ripetuti né note doppie in memoria (v22).
- 11 dic: aggiunti `tools/log.py` ed `e2e.py`. Letto il registro del 10 dic (vedi problemi aperti). Discussa la direzione prodotto: app generalista, l'esperienza come prodotto. Creato questo file.
- 13 dic: banco di prova a voce sul PC Windows (browser integrato + voce finta); radio corretta: eventi da qualsiasi dispositivo (v32), ruolo del DJ ricordato tra le sessioni (v33). Fra i modelli disponibili ci sono anche gemini-4-live e gemini-3.8-live-extended-thinking (non provati).
- 12 dic sera: business plan della radio (artifact Docs «Business plan: radio AI anni 80»); tolto il modello di riserva spento e aggiunte indicazioni per gli amici nelle impostazioni (v31). Tasto RADIO (v30). Audio verso il Fire Stick con CastBay (AirPlay, sideload da F-Droid): Spotify funziona; gli MP3 aperti in Safari no, perché passa solo il link e CastBay non legge quel file.
- 11-12 dic: ricerca Spotify robusta (v23), tolto il Client ID predefinito (v24), prova guidata con l'app vera (v26) e prima prova riuscita, un cambio di schermo per richiesta (v27), banco di prova con Gemini e Spotify veri (v28, in attesa dei domini), radio MVP con lettore nella pagina e voce che parla sopra la musica (v29).
