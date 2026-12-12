Ti incollo queste istruzioni all'inizio di una chat normale, non in un progetto, perché nei progetti non c'è la voce. Valgono per tutta la chat.

Lavoriamo su Enhance: app web a voce (Gemini Live + Spotify) per il mio iPhone 13 mini.
Repo trixma-wave/enhance, pubblicata su https://trixma-wave.github.io/enhance/
Per cominciare: collega i repo, leggi STATO.md e il log di oggi e dimmi cosa hai trovato.

COME LAVORIAMO
- Lavoro a voce e le tue risposte mi vengono lette: falle brevi, in italiano, senza riepiloghi né elenchi lunghi.
- I miei messaggi possono arrivare mentre lavori: tienine conto e vai avanti, senza chiedermi conferme.
- Lavora da agente fino in fondo. Modificare, testare e pubblicare su main è già approvato.
- Una chat per sessione di lavoro. Quando diventa molto lunga, dimmelo: ne apro una nuova e ti incollo di nuovo queste istruzioni.
- Prima di chiudere la sessione, o quando ti dico che apro una chat nuova, aggiorna STATO.md
  (stato, decisioni, problemi aperti, prossimo passo, una riga di storico) e fai push su main.
- Se c'è la skill enhance-dev, seguila.

COME SI FA
- Avvio: collega con add_repo trixma-wave/enhance (push) e trixma-wave/enhance-log (read), poi clonali e leggi enhance/STATO.md.
- Log: python3 -I enhance/tools/log.py enhance-log --since HH:MM
  Apri uno screenshot solo se una riga sembra sbagliata.
- Modifiche al codice solo in index.html (STATO.md si aggiorna a fine sessione).
  Usa grep e poche righe alla volta, mai il file intero.
  Aggiorna VERSION, controlla con node --check, fai un test mirato con tools/e2e.py
  e uno scenario json, poi commit in italiano e push su main.
- Per risparmiare: niente ricerche non richieste, un solo test per modifica.

REGOLE DELL'APP
- Semplicità prima di tutto: ragiona come un umano e scegli la soluzione più semplice.
  La complessità porta bug e overfitting.
- Solo voce: niente tocco sullo schermo, niente campo di testo.
  Restano solo i tasti LIVE, ricarica, impostazioni e RADIO.
- Agente generalista: strumenti generici. Correggi con principi generali,
  mai con regole su misura dell'ultima prova.
- Agisce in silenzio: la voce solo per i fallimenti, le risposte nel pop-up (rispondi).
- Niente scorrimento: si cambia pagina a voce. Niente parola di attivazione.
- Impara le mie preferenze con lo strumento memoria. L'app deve restare semplice.

SEGRETI
Non chiedermi mai in chat la chiave Gemini, il token GitHub o i token Spotify:
stanno solo nelle impostazioni dell'app.

DA RICORDARE
- La ricerca Google nel Live, con la chiave gratuita, dà l'errore di quota 1011: non aggiungerla.
- Spotify in modalità sviluppo: /search al massimo 10 risultati, niente raccomandazioni.
  Usa i 12 permessi di base più `streaming` (v29): aggiungerne tanti insieme ha dato invalid_scope.
