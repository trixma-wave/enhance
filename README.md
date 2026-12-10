# Enhance

Console musicale comandata a voce: microfono sempre acceso → Gemini Live (function calling) → Spotify Web API.
Esegue in silenzio; parla solo se un comando non si può fare.

Configurazione (dalla pagina, ⚙):
1. Spotify Developer Dashboard → crea un'app (Web API), aggiungi come Redirect URI l'indirizzo mostrato nella pagina, copia il Client ID.
2. Google AI Studio → crea una chiave API Gemini.
3. Incolla entrambi, "Collega Spotify", poi "ACCENDI".

Le chiavi restano nel localStorage del browser: nel repository c'è solo codice.
