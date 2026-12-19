// node leggi.cjs <camminata.log> <osservatore.txt>
// Una sola acquisizione per file. Nessuna scrittura, nessun controllo periodico.
'use strict';
function analizza(log, osservatore) {
  const righe = testo => testo.replace(/^\uFEFF/, '').split(/\r?\n/).slice(0, -1);
  const gioco = righe(log), obs = righe(osservatore);
  const risultato = {finestre: [], strumenti: [], gpu: [], dump: [], atteseCorpi: [],
    caricamenti: [], font: [], perf: [], avvisi: []};
  const {finestre, strumenti, gpu, dump, atteseCorpi, caricamenti, font, perf, avvisi} = risultato;
  let dettagli = [], salti = [], totale = 0, fine = 0, record = 0;
  let inizio = false;
  const maxMs = lista => lista.reduce((m,x) => Math.max(m,x.ms),0);
  for (const [i,r] of obs.entries()) {
    const m = r.match(/^\[\s*([\d.]+)s\] (.+)$/);
    if (!m) continue;
    const s = +m[1], msg = m[2], rigaObs = i+1;
    if (msg.includes('=== OSSERVATORE')) {
      if (inizio) throw Error('Selezionare una sola sessione osservatore');
      inizio = true;
    }
    risultato.ultimoSecondo = s;
    const hit = msg.match(/^SCATTO (\d+) ms/);
    if (hit) {
      dettagli.push({s,ms:+hit[1],rigaObs});
      for (let k=strumenti.length-1;k>=0;k--) {
        const evento = strumenti[k];
        if (s-evento.s>4.5) break;
        if (s<=evento.s+evento.intervalloS) evento.scattiDettagliati.push(+hit[1]);
      }
    }
    const salto = msg.match(/^SALTA di (\d+) m davanti: SkeletalMeshActor_/);
    if (salto) salti.push(+salto[1]);
    if (/ProfileGPU|stat dumpave/i.test(msg)) {
      const tipo = msg.includes('ProfileGPU')?'GPU':'DumpAve';
      strumenti.push({tipo,s,rigaObs,msg,intervalloS:tipo==='GPU'?2:4.5,scattiDettagliati:[]});
    }
    const w = msg.match(/=== 10 s: (\d+) fps medi, .*peggiore (\d+) ms, scatti >50 ms: (\d+) \(totale (\d+)\), popping totale (\d+)/);
    if (!w) continue;
    const [,fps,max,scatti,cumulato,popping] = w.map(Number);
    if (cumulato !== totale + scatti) avvisi.push('Contatore discontinuo alla riga '+rigaObs);
    totale = cumulato;
    record = Math.max(record,max);
    finestre.push({fine:s,rigaObs,fps,max,scatti,totale,popping,
      senzaDettaglio:scatti-dettagli.length,maxDettaglio:maxMs(dettagli)});
    fine = s;
    dettagli = [];
  }
  risultato.riepilogo = {fine,totale,recordMs:record,
    senzaDettaglio:finestre.reduce((n,w)=>n+w.senzaDettaglio,0),
    dettagliDopoFine:dettagli.length,salti:salti.length,
    metri:salti.length?[salti.reduce((a,b)=>Math.min(a,b)),salti.reduce((a,b)=>Math.max(a,b))]:[]};
  if (!log.endsWith('\n') || !osservatore.endsWith('\n')) avvisi.push('Ultima riga incompleta esclusa');
  if (!finestre.length) avvisi.push('Nessuna finestra completa');
  // Confronto sui tempi dell'osservatore, senza assumere che coincidano con l'orologio UE.
  for (const evento of strumenti) {
    if (risultato.ultimoSecondo < evento.s+evento.intervalloS) evento.incompleto = true;
  }
  let cammino = false, media, profilo, indice = 0;
  for (const [i,r] of gioco.entries()) {
    const riga = i+1;
    if (r.includes('LogInit: Command Line:')) {
      risultato.parametri = r.match(/-Res[XY]=\d+|-CoreLimit=\d+|-dx\d+|-RenderOffscreen|-GolaLeggera|t\.MaxFPS \d+|scalability \d+|gola\.Risoluzione \d+/gi);
    }
    if (/\[CAMMINATA\].*parto da/.test(r)) cammino = true;
    const attesa = r.match(/Waiting for skinned assets.*\((SK_Umano_\w+)\)/);
    if (attesa) atteseCorpi.push({riga,cammino,nome:attesa[1]});
    const flush = r.match(/FlushAsyncLoading\((\d+)\)/);
    if (cammino && flush) caricamenti.push({riga,id:+flush[1]});
    const ttf = r.match(/Took ([\d.]+) seconds to synchronously load.*\/([^/']+\.ttf)/);
    if (cammino && ttf) font.push({riga,ms:+ttf[1]*1000,nome:ttf[2]});
    const p = r.match(/\[PERF\].*fps (\d+) \| gioco ([\d.]+) ms .*scheda ([\d.]+) ms .*Folla ([\d.]+)/);
    if (cammino && p) perf.push({riga,fps:+p[1],gioco:+p[2],gpu:+p[3],folla:+p[4]});
    if (r.includes('[OSSERVA]') && /ProfileGPU|stat dumpave/i.test(r)) {
      const evento = strumenti[indice++];
      if (evento && r.includes(evento.msg)) evento.rigaLog = riga;
      else avvisi.push('Marcatore non allineato alla riga log '+riga);
      profilo = null;
    }
    const frame = r.match(/GPU Profile for Frame (\d+)/);
    if (frame) {
      profilo = {riga,frame:+frame[1],flushRicorsivi:0};
      gpu.push(profilo);
    }
    if (profilo) {
      const tempo = r.match(/- Frame Time\s*: ([\d.]+)ms/);
      if (tempo) profilo.ms = +tempo[1];
      if (r.includes('FlushRenderingCommands called recursively')) profilo.flushRicorsivi++;
      if (r.includes('VisualizerSpawnPoint')) profilo.avvisoTab = riga;
      const taa = r.match(/TAA\(.*?\) (\d+x\d+ -> \d+x\d+)/);
      if (taa) profilo.risoluzione = taa[1];
      if (/SlateUI Title = .*Visualizer/.test(r)) {
        const col = r.split('┃')[2]?.split('│');
        if (col?.length===6) profilo.visualizzatore = {riga,draw:+col[0],ms:parseFloat(col[5])};
      }
      if (r.includes('[OSSERVA] SCATTO')) profilo = null;
    }
    const frames = r.match(/LogStats: .*?(\d+) frames, average/);
    if (frames) {
      media = {riga,frames:+frames[1],tempi:[]};
      dump.push(media);
    }
    const stat = r.match(/LogStats:\s+([\d.]+)ms .*? -  (FrameTime|Game thread tick wait time|GameEngine Tick|Total Slate Tick Time|GolaGameMode|Flush Async Loading GT|PostLoadObjects GT|AnimGameThreadTime)\b/);
    if (media && stat) media.tempi.push({riga,voce:stat[2],ms:+stat[1]});
    if (!r.includes('LogStats:')) media = null;
  }
  if (!cammino) avvisi.push('Partenza non rilevata, caricamenti e PERF non classificati');
  if (strumenti.some(x=>!x.rigaLog)) avvisi.push('Verificare sessione e completezza dei due registri');
  risultato.note = 'Solo righe terminate. Totali dalle finestre chiuse. Intervalli indicativi dalla richiesta dello strumento, senza attribuzione causale. Tempi DumpAve inclusivi, non sommare.';
  return risultato;
}
module.exports = analizza;
if (require.main === module) {
  const fs = require('node:fs');
  function leggi(percorso) {
    const fd = fs.openSync(percorso,'r');
    try {
      const n = fs.fstatSync(fd).size;
      if (n>16*1024*1024) throw Error('Registro oltre 16 MiB');
      const buf = Buffer.alloc(n);
      const letti = fs.readSync(fd,buf,0,n,0);
      if (letti !== n) throw Error('Lettura incompleta');
      return buf.toString('utf8');
    } finally { fs.closeSync(fd); }
  }
  if (process.argv.length!==4) throw Error('Uso: node leggi.cjs camminata.log osservatore.txt');
  console.log(JSON.stringify(analizza(leggi(process.argv[2]),leggi(process.argv[3])),null,2));
}
