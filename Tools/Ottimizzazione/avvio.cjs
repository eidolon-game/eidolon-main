// Uso: node avvio.cjs file1.log [file2.log ...]  (solo lettura, JSON su stdout)
'use strict';
const fs = require('node:fs');
const path = require('node:path');

function eventi(testo) {
  const righe = [];
  for (const [i, r] of testo.replace(/^\uFEFF/, '').split(/\r?\n/).entries()) {
    const m = r.match(/^\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d):(\d{3})\]\[\s*(\d+)\](.*)$/);
    if (!m) continue;
    const [,a,mo,g,h,mi,s,ms,f,msg] = m;
    righe.push({n:i+1, t:Date.UTC(+a,mo-1,+g,+h,+mi,+s,+ms), f:+f, msg});
  }
  return righe;
}

function intervallo(a,b) {
  if (!a || !b || b.n<a.n || b.t<a.t) return null;
  return {ms:b.t-a.t, righe:[a.n,b.n], frameLog:[a.f,b.f]};
}

function leggi(testo, nome) {
  const e = eventi(testo);
  if (!e.length) throw Error('Nessuna data Unreal in '+nome);
  const cerca = (re, lista=e) => lista.find(x=>re.test(x.msg));
  const trova = (re, lista=e) => lista.filter(x=>re.test(x.msg));
  function misura(re, lista=e) {
    const x = cerca(re,lista);
    return x ? {valore:+x.msg.match(re)[1],riga:x.n} : null;
  }
  const comando = testo.match(/^LogInit: Command Line: (.+)$/m)?.[1] || '';
  const init = cerca(/LogLoad: \(Engine Initialization\) Total time/);
  const scena = cerca(/LogLoad: LoadMap: \/Game\/LaGola\/Maps\/Gola\b/);
  const carico = cerca(/LogLoad: Took [\d.]+ seconds to LoadMap\(\/Game\/LaGola\/Maps\/Gola\)/);
  const avvio = cerca(/\[MEMORIA\] fase=avvio\b/);
  const citta = cerca(/\[MEMORIA\] fase=citta\b/);
  const prima = cerca(/\[MEMORIA\] fase=prima_discesa piano=0\b/);
  const stop = e.find(x=>x.n>(prima?.n??0) && /\[MEMORIA\] fase=prima_discesa\b|Engine exit requested/.test(x.msg));
  const piano = prima ? e.filter(x=>x.n>=prima.n && x.n<(stop?.n??Infinity)) : [];
  const pre = e.filter(x=>x.n<(prima?.n??Infinity));
  const mappa = scena && carico ? e.filter(x=>x.n>=scena.n && x.n<=carico.n) : [];
  const dopoInit = e.filter(x=>x.n>(init?.n??Infinity));
  const elenco = (re,lista) => trova(re,lista).map(x=>({riga:x.n,nome:x.msg.match(re)[1]}));
  const modelli = /Waiting for skinned assets to be ready [^()]+\(([^)]+)\)/;
  const vestiti = /pezzi senza materiale vestiti: (\d+)/;
  const finestre = trova(/\[OSSERVA\] === 10 s: .*peggiore \d+ ms, scatti >50 ms: \d+ \(totale \d+\)/,pre);
  const gpu = cerca(/\[OSSERVA\] ProfileGPU/,pre);
  const primaGpu = finestre.filter(x=>x.n<(gpu?.n??Infinity));
  const sintesi = lista => {
    if (!lista.length) return null;
    const max = lista.reduce((v,x)=>Math.max(v,+x.msg.match(/peggiore (\d+) ms/)[1]),0);
    return {finestre:lista.length,ultimaRiga:lista.at(-1).n,peggioreMs:max,
      totale:+lista.at(-1).msg.match(/\(totale (\d+)\)/)[1]};
  };
  const out = {
    file:nome, chiuso:!!cerca(/Log file closed/),
    opzioni:comando.match(/-Res[XY]=\d+|-CoreLimit=\d+|-dx\d+|-RenderOffscreen|-GolaLeggera\b|-camminata\b|-provaatelier|-provaspadacenere|-foto\b|-fotozonapiano=\d+|-osserva\b|scalability \d+|gola\.Risoluzione \d+|t\.MaxFPS \d+|r\.Streaming\.PoolSize \d+/gi),
    avvio:{
      motoreS:misura(/LogLoad: \(Engine Initialization\) Total time: ([\d.]+) seconds/),
      mappaS:misura(/LogLoad: Took ([\d.]+) seconds to LoadMap/,mappa),
      avvioCitta:intervallo(avvio,citta),
      fineMappaFineInit:intervallo(carico,init),
      fineInitPrimaRigaFrame1:intervallo(init,dopoInit.find(x=>x.f===1)),
      atteseScheletriMappa:mappa.length ? trova(modelli,mappa).length : null,
      scacchiLimite40:misura(/pezzi con materiale a scacchi: (\d+)/,mappa),
      slotSostituiti:misura(vestiti,pre),
      osservatorePrimaProfilo:sintesi(primaGpu),
      osservatoreTotale:sintesi(finestre)
    },
    piano1:null
  };
  const fase = cerca(/\[MEMORIA\] fase=piano piano=1\b/,piano);
  const riepilogo = cerca(/\[Gola\] piano 1: \d+ caselle calpestabili, \d+ mostri/,piano);
  if (!fase && !riepilogo) return out;
  const rilascio = cerca(/\[MEMORIA\] fase=rilascio\b/,piano);
  const vestizione = cerca(vestiti,piano);
  const presenti = riepilogo ? piano.filter(x=>x.n<=riepilogo.n) : [];
  const frameSeguente = riepilogo && piano.find(x=>x.n>riepilogo.n && x.f!==riepilogo.f);
  const primaDelCambio = frameSeguente && piano.filter(x=>x.n<frameSeguente.n);
  const codici = new Map();
  for (const x of trova(/\[FOTODIAG\]/,piano)) {
    const nomePadre = x.msg.match(/\(padre ([^)]+)\)/)?.[1] || 'non identificato';
    codici.set(nomePadre,(codici.get(nomePadre)||0)+1);
  }
  const foto = trova(/\[FOTO\] zona\d+_\d+$/,piano).map(x=>{
    const zona = x.msg.split(' ').at(-1);
    const fine = piano.find(y=>y.n>x.n && y.f===x.f && y.msg.includes('Tracing Screenshot "'+zona+'"'));
    return {zona,richiesta:x.n,traccia:intervallo(x,fine)};
  });
  const storie = trova(/\[STORIE\] parte /,piano).map(x=>{
    const id = x.msg.split('parte ')[1].trim();
    const prossima = piano.find(y=>y.n>x.n && (y.f!==x.f || y.msg.includes('[STORIE] parte ')));
    const nelloStessoFrame = piano.filter(y=>y.n>=x.n && y.n<(prossima?.n??Infinity));
    const fase1 = nelloStessoFrame.find(y=>y.msg.includes('[STORIE] '+id+' fase 1: inizio'));
    const tratto = nelloStessoFrame.filter(y=>y.n<=(fase1?.n??Infinity));
    return {id,riga:x.n,inizio:intervallo(x,fase1),
      luoghiIgnorati:elenco(/luogo sconosciuto: (\S+)/,tratto),
      attese:elenco(modelli,tratto),
      flush:elenco(/FlushAsyncLoading\((\d+)\)/,tratto)};
  });
  out.piano1 = {
    rilascio:intervallo(prima,rilascio), costruzione:intervallo(rilascio,fase),
    dopoCostruzione:intervallo(fase,riepilogo), finoARiepilogo:intervallo(prima,riepilogo),
    primaRigaFrameDiverso:intervallo(prima,frameSeguente),
    caselle:misura(/piano 1: (\d+) caselle calpestabili/,piano),
    mostri:misura(/caselle calpestabili, (\d+) mostri/,piano),
    memoriaMiB:trova(/\[MEMORIA\]/,presenti).map(x=>({riga:x.n,processo:misura(/processoMiB=(\d+)/,[x])?.valore,liberi:misura(/liberiMiB=(\d+)/,[x])?.valore})),
    atteseFinoARiepilogo:riepilogo ? elenco(modelli,presenti) : null,
    avvisiStimaOltreLimite:trova(/AssetCompile memory estimate is greater/,presenti).map(x=>x.n),
    statichePrimaDelCambio:primaDelCambio ? trova(/Waiting on static mesh StaticMesh/,primaDelCambio).length : null,
    materialiAssenti:elenco(/Failed to find object 'MaterialInterface ([^']+)'/,piano),
    slotSostituiti:misura(vestiti,piano), daRiepilogoALogSostituzioni:intervallo(riepilogo,vestizione),
    osservatore:sintesi(trova(/\[OSSERVA\] === 10 s: .*peggiore \d+ ms, scatti >50 ms: \d+ \(totale \d+\)/,piano)),
    campioni:trova(/\[PERF\].*piano 1 \(/,piano).map(x=>({riga:x.n,fps:misura(/fps (\d+)/,[x])?.valore,
      gioco:misura(/gioco ([\d.]+)/,[x])?.valore,disegno:misura(/disegno ([\d.]+)/,[x])?.valore,gpu:misura(/scheda ([\d.]+)/,[x])?.valore})),
    storie,foto,raggiPerPadre:Object.fromEntries(codici),
    deltaAutomationS:trova(/Ignoring very large delta of [\d.]+ seconds/,piano)
      .map(x=>misura(/delta of ([\d.]+) seconds/,[x]))
  };
  return out;
}

function confronta(dati) {
  const p = dati.filter(x=>x.piano1?.finoARiepilogo);
  return {prove:dati, scartiDalPrimoPianoMisuratoMs:p.slice(1).map(x=>{
    const base = p[0];
    const differenze = {};
    for (const k of ['rilascio','costruzione','dopoCostruzione','finoARiepilogo']) {
      const a = base.piano1[k], b = x.piano1[k];
      differenze[k] = a && b ? b.ms-a.ms : null;
    }
    return {base:base.file,prova:x.file,differenze};
  }),limiti:[
    'Scarti descrittivi. Controllare percorso, piano generato, opzioni e cache prima di confrontare le prestazioni.',
    'Intervalli fra righe in ms, non tempi di rendering o durata delle singole attese. null indica una misura assente.',
    'I totali OSSERVA sono cumulativi della sessione. Le finestre possono attraversare una discesa.',
    'Le sostituzioni contano slot. Le segnalazioni di memoria sono stime. Le fotografie aggiungono lavoro.'
  ]};
}
function file(nome) {
  if (fs.statSync(nome).size>16*1024*1024) throw Error('Registro oltre 16 MiB');
  return leggi(fs.readFileSync(nome,'utf8'),path.basename(nome));
}
module.exports = {leggi,confronta,file};
if (require.main===module) {
  const arg = process.argv.slice(2);
  if (!arg.length) throw Error('Uso: node avvio.cjs file1.log [file2.log ...]');
  console.log(JSON.stringify(confronta(arg.map(file)),null,2));
}
