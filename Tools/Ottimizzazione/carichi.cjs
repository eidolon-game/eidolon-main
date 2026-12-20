// Confronto fuori dal gioco. Riutilizza avvio.cjs senza modificarlo.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {leggi} = require('./avvio.cjs');

function analizza(testo,nome='camminata.log',simboli='') {
  const {avvio,opzioni,chiuso} = leggi(testo,nome);
  const stack = new Map();
  for (const r of simboli.split(/\r?\n/)) {
    const m = r.trim().match(/^([a-f\d]+) -> (.+)$/i);
    if (m && !m[2].startsWith('?')) stack.set(m[1].toLowerCase(),m[2]);
  }
  const scatti=[], flush=[], richieste=[], avvisi=[];
  let inizio, fine, attiva, riepilogo, tappa, controllo;
  for (const [i,r] of testo.split(/\r?\n/).entries()) {
    const n=i+1;
    const d=r.match(/^\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d):(\d{3})\]\[\s*(\d+)\]/);
    if (!d) continue;
    const t=Date.UTC(+d[1],d[2]-1,+d[3],+d[4],+d[5],+d[6],+d[7]);
    if (/\[CAMMINATA\].*parto da/.test(r)) {
      if (inizio) throw Error('Selezionare un solo giro');
      inizio=n;
    }
    const arrivo=r.match(/\[CAMMINATA\] FINE: tappe raggiunte (\d+) su (\d+), blocchi (\d+)/);
    if (arrivo) {
      fine=n;
      controllo={arrivi:+arrivo[1],tappe:+arrivo[2],blocchi:+arrivo[3]};
    }
    const verso=r.match(/\[CAMMINATA\]\s+verso (.+?): sono a /);
    if (verso) tappa=verso[1];
    const s=r.match(/\[OSS_SCATTO\] frame=(\d+) ms=([\d.]+) t=([\d.]+) x=(-?\d+) y=(-?\d+) z=(-?\d+)/);
    if (s && !fine) scatti.push({n,t,frame:+s[1],ms:+s[2],s:+s[3],xyz:s.slice(4).map(Number),tappa});
    const f=r.match(/LogStreaming: .*?FlushAsyncLoading\(([^)]*)\)/);
    if (f && inizio && !fine) flush.push({n,t,indice:+d[8],id:f[1]});
    const on=r.match(/\[LG_CARICHI\] da=(\d+) a=(\d+) limite=(\d+)/);
    if (on) attiva={da:on[1],a:on[2],limite:+on[3]};
    const end=r.match(/\[LG_CARICHI\] registrati=(\d+) scartati=(\d+)/);
    if (end) riepilogo={registrati:+end[1],scartati:+end[2]};
    const q=r.match(/\[LG_CARICO\] frame=(\d+) tipo=(sync|flush) costo_us=([\d.]+) rva=([a-fA-F0-9,-]+) nome=(.+)$/);
    if (q) {
      const rva=q[4]==='-'?[]:q[4].toLowerCase().split(',');
      richieste.push({riga:n,frame:+q[1],tipo:q[2],costoSondaUs:+q[3],pacchetto:q[5]==='-'?null:q[5],
        chiamanti:rva.map(id=>({rva:id,simbolo:stack.get(id)??null}))});
    }
  }
  if (!inizio || !fine || !chiuso) avvisi.push('Camminata incompleta o registro aperto');
  if (scatti.length!==avvio.osservatoreTotale?.totale) avvisi.push('Verificare ultime finestre e copertura OSS_SCATTO');
  if (!attiva) avvisi.push('Sonda non rilevata. Nessuna attribuzione diretta.');
  else if (!riepilogo || riepilogo.registrati!==richieste.length || riepilogo.scartati)
    avvisi.push('Traccia incompleta o limite raggiunto');
  const perFrame = new Map();
  for (const q of richieste) {
    if (!perFrame.has(q.frame)) perFrame.set(q.frame,[]);
    perFrame.get(q.frame).push(q.riga);
  }
  // L'indice UE a tre cifre ricomincia da zero. Non usarlo come chiave globale.
  // Evidenzia solo righe vicine nel tempo, senza associarle a un pacchetto.
  const dettagli = scatti.map(({t,...s})=>({
    ...s,
    flushEntro1s:flush.filter(f=>Math.abs(f.t-t)<=1000).map(f=>({
      riga:f.n,id:f.id,indice:f.indice,deltaLogMs:f.t-t})),
    richiestePrecedente:perFrame.get(s.frame-1)||[],
    richiesteCorrente:perFrame.get(s.frame)||[]
  })).sort((a,b)=>b.ms-a.ms);
  const init=avvio.motoreS?.valore, mappa=avvio.mappaS?.valore, coda=avvio.fineMappaFineInit?.ms;
  const residuo=[init,mappa,coda].every(Number.isFinite) ? Math.round((init-mappa)*1000-coda) : null;
  const somma=lista=>+lista.reduce((v,s)=>v+s.ms,0).toFixed(2);
  return {nome,opzioni,chiuso,avvio,residuoPrimaMappaMs:residuo,controllo,
    conteggi:{dettagli:dettagli.length,oltre100:dettagli.filter(s=>s.ms>100).length,
      oltre250:dettagli.filter(s=>s.ms>250).length,oltre400:dettagli.filter(s=>s.ms>400).length,
      durataFrameLentiMs:somma(dettagli),righeFlush:flush.length,
      scattiConFlushEntro1s:dettagli.filter(s=>s.flushEntro1s.length).length},
    sonda:{attiva:attiva??null,riepilogo:riepilogo??null,richieste},avvisi,dettagli,
    limiti:'FApp misura il delta al cambio di frame. Osservare prima N-1 e poi N. I delta delle righe Flush sono correlazioni. costoSondaUs misura la raccolta della pila, non il caricamento.'};
}

module.exports={analizza};
if (require.main===module) {
  const [file,modo]=process.argv.slice(2);
  if (!file || (modo && !['--rva','--simboli','--sintesi'].includes(modo)))
    throw Error('Uso: node carichi.cjs camminata.log [--rva|--simboli|--sintesi]');
  if (fs.statSync(file).size>16*1024*1024) throw Error('Registro oltre 16 MiB');
  const risultato=analizza(fs.readFileSync(file,'utf8'),path.basename(file),
    modo==='--simboli'?fs.readFileSync(0,'utf8'):'');
  if (modo==='--rva') {
    const unici=new Set(risultato.sonda.richieste.flatMap(q=>q.chiamanti.map(c=>c.rva)));
    console.log([...unici].join(','));
  } else {
    if (modo==='--sintesi') {
      risultato.dettagli=risultato.dettagli.slice(0,12);
      const righe=new Set(risultato.dettagli.flatMap(s=>s.richiestePrecedente.concat(s.richiesteCorrente)));
      risultato.sonda.richieste=risultato.sonda.richieste.filter(q=>righe.has(q.riga));
    }
    console.log(JSON.stringify(risultato,null,2));
  }
}
