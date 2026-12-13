// Banco di prova a voce per Enhance, da eseguire nella pagina dell'app (javascript_tool del browser integrato
// sul PC di Valerio) PRIMA di premere ACCENDI. Sostituisce il microfono con una sorgente audio finta e fa
// pronunciare le frasi alla sintesi vocale di Gemini, con la chiave già salvata nelle impostazioni dell'app
// (non esce mai dalla pagina). Poi: click vero su ACCENDI, quindi `await __fm.say('Mostrami i miei album')`
// e `__log(n)` per leggere il registro dalla voce n in poi (`__N()` = numero di voci attuali).
// Il browser integrato non ha Widevine: la musica suona su un altro dispositivo Spotify, non nella pagina.
window.__fm = (() => {
  const ctx = new AudioContext({sampleRate: 24000}), dest = ctx.createMediaStreamDestination();
  const orig = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
  navigator.mediaDevices.getUserMedia = async c => (c && c.audio) ? dest.stream : orig(c);
  const key = () => JSON.parse(localStorage.getItem('lente.gkey'));
  async function say(text, voice = 'Charon'){
    await ctx.resume();
    const r = await fetch('https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent', {
      method: 'POST', headers: {'x-goog-api-key': key(), 'Content-Type': 'application/json'},
      body: JSON.stringify({contents: [{parts: [{text}]}], generationConfig: {responseModalities: ['AUDIO'],
        speechConfig: {voiceConfig: {prebuiltVoiceConfig: {voiceName: voice}}}}})});
    if(!r.ok) throw new Error('TTS ' + r.status);
    const p = (await r.json()).candidates[0].content.parts.find(p => p.inlineData);
    const buf = await ctx.decodeAudioData(Uint8Array.from(atob(p.inlineData.data), c => c.charCodeAt(0)).buffer);
    const src = ctx.createBufferSource(); src.buffer = buf; src.connect(dest); src.start();
    return {secondi: +buf.duration.toFixed(1)};
  }
  return {ctx, dest, say};
})();
window.__N = () => JSON.parse(localStorage.getItem('lente.journal') || '[]').length;
window.__log = (from = 0) => JSON.parse(localStorage.getItem('lente.journal') || '[]').slice(from)
  .filter(e => e.tipo !== 'microfono').map(e => { const {id, t, ...rest} = e; return t.slice(11, 19) + ' ' + JSON.stringify(rest).slice(0, 450); });
