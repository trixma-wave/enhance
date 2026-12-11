# Stato di Enhance

Leggi questo file all'avvio di ogni sessione di lavoro.
Prima di chiudere la sessione, o quando Valerio dice che apre una chat nuova, aggiornalo e fai push su main:
stato attuale, decisioni nuove, problemi aperti, prossimo passo, una riga nello storico.
Tienilo sotto le 150 righe: riassumi le sessioni vecchie invece di accumularle.
Niente chiavi, token o dati personali: il repository è pubblico.

## Stato attuale (11 dic 2026, v22)

- Tutta l'app sta in `index.html` (GitHub Pages: https://trixma-wave.github.io/enhance/), pensata per iPhone 13 mini.
- Modello: `gemini-3.8-live`. Se la quota finisce passa da solo a `gemini-3.1-flash-live-preview` per il resto della giornata.
- Microfono sempre acceso con rilevatore di voce locale e pre-buffer: la sessione Gemini si apre quando parli e si chiude dopo 15 s di silenzio.
- Strumenti dell'agente, tutti generici: `spotify` (Web API completa), `mostra`, `pagina`, `evidenzia`, `web`, `memoria`, `rispondi`, `avvisa`.
- Il registro d'uso (turni, azioni, errori, screenshot) va da solo nel repository privato `trixma-wave/enhance-log`.
- Strumenti di sviluppo (11 dic): `tools/log.py` legge il registro, `tools/e2e.py` + uno scenario json fanno il test end-to-end (esempio: `tools/scenario-example.json`).

## Regole decise

- Semplicità prima di tutto: ragiona come un umano e scegli la soluzione più semplice. La complessità porta bug e overfitting.
- Solo voce: niente tocco, niente campo di testo. Restano solo i tasti LIVE, ricarica e impostazioni.
- Niente scorrimento: si cambia pagina a voce. Griglia 3x3, nove elementi per pagina. Niente parola di attivazione.
- Agisce in silenzio. La voce serve solo per i fallimenti (`avvisa`); le risposte vanno nel pop-up (`rispondi`).
- Agente generalista: si corregge con principi generali, mai con regole su misura dell'ultima prova.
- Impara le preferenze con lo strumento `memoria`, che salva nel telefono. L'app deve restare semplice.
- Direzione prodotto: app generalista, e il prodotto è l'esperienza d'uso in stile cyberpunk (alla Blade Runner): schede visuali, ingrandire, selezionare.
- I segreti (chiave Gemini, token GitHub, token Spotify) stanno solo nelle impostazioni dell'app, mai in chat né nel repo.

## Vincoli tecnici noti

- La ricerca Google nel Live, con la chiave gratuita, dà l'errore di quota 1011: non va aggiunta.
- Spotify in modalità sviluppo: /search restituisce al massimo 10 risultati e non ci sono raccomandazioni.
- Spotify: usare i 12 permessi attuali, perché aggiungerne altri dà invalid_scope.
- Su GitHub Pages niente account sviluppatore Apple: l'app resta una web app.

## Problemi aperti (dal registro del 10 dic, dopo la v22)

1. Ricerca Spotify: il modello sbaglia spesso la chiamata a /search (manca `type`, corpo in una GET, parametri nel percorso) e servono 2-3 tentativi. Proposta: per le GET, trasformare il corpo e la parte dopo "?" in parametri, con errori più chiari.
2. A volte il modello scrive testo spurio in altre lingue (per esempio bengalese, "mochila").
3. Preferenze dette a voce e salvate nella memoria dell'app: le frasi di Valerio in basso sullo schermo, griglia a multipli di nove (oggi 10 risultati danno 9 + 1). Va verificato che l'app le rispetti.
4. Errore occasionale "Collegamento aperto in un'altra finestra" all'avvio.
5. Il README cita ancora la ricerca Google, che è stata tolta.

Prossimo passo: punto 1.

## Storico

- 10 dic: nasce l'app ("Lente", poi "Esper", poi "Enhance"). In giornata: registro d'uso con invio automatico, pagine senza scroll, niente parola di attivazione, agente generalista con strumenti generici, sessioni Gemini solo mentre parli, passaggio automatico di modello quando finisce la quota, tolta la ricerca Google (quota 1011), permessi Spotify riportati a quelli funzionanti, niente ridisegni a raffica, solo voce con risposte nel pop-up, niente comandi ripetuti né note doppie in memoria (v22).
- 11 dic: aggiunti `tools/log.py` ed `e2e.py`. Letto il registro del 10 dic (vedi problemi aperti). Discussa la direzione prodotto: app generalista, l'esperienza come prodotto. Creato questo file.
