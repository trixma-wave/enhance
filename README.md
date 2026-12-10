# Enhance

Console comandata a voce: microfono sempre acceso → agente Gemini Live con pochi strumenti generici
(Spotify Web API completa, ricerca Google, lettura web, disegno dello schermo, pagine, avviso vocale).
Niente comandi cablati: l'agente decide come soddisfare ogni richiesta. Esegue in silenzio; parla solo se non può.

Configurazione (dalla pagina, ⚙):
1. Spotify Developer Dashboard → crea un'app (Web API), aggiungi come Redirect URI l'indirizzo mostrato nella pagina, copia il Client ID.
2. Google AI Studio → crea una chiave API Gemini.
3. Incolla entrambi, "Collega Spotify", poi "ACCENDI".

Le chiavi restano nel localStorage del browser: nel repository c'è solo codice.
