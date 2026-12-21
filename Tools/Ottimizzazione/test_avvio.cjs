'use strict';
const assert = require('node:assert/strict');
const path = require('node:path');
const {leggi,confronta,file} = require('./avvio.cjs');

const simulato = [
  '[2026.12.20-23.59.59:980][999]LogTemp: [MEMORIA] fase=prima_discesa piano=0',
  '[2026.12.20-23.59.59:990][999]LogTemp: [MEMORIA] fase=rilascio piano=0',
  '[2026.12.21-00.00.00:020][999]LogTemp: [MEMORIA] fase=piano piano=1',
  '[2026.12.21-00.00.00:030][999]LogTemp: [Gola] piano 1: 10 caselle calpestabili, 2 mostri',
  '[2026.12.21-00.00.00:040][  0]LogTemp: [Gola] pezzi senza materiale vestiti: 7',
  '[2026.12.21-00.00.00:045][  1]LogTemp: [FOTO] zona1_1',
  '[2026.12.21-00.00.00:047][  1]LogCore: Tracing Screenshot "zona2_1"',
  '[2026.12.21-00.00.00:051][  2]LogTemp: [MEMORIA] fase=prima_discesa piano=1',
  '[2026.12.21-00.00.00:070][  2]LogTemp: [STORIE] parte altro'
];
const sim = leggi(simulato.join('\r\n'),'simulato');
assert.equal(sim.piano1.finoARiepilogo.ms,50);
assert.equal(sim.piano1.primaRigaFrameDiverso.ms,60);
assert.equal(sim.piano1.slotSostituiti.valore,7);
assert.equal(sim.piano1.foto[0].traccia,null);
assert.equal(sim.piano1.storie.length,0);
assert.equal(sim.piano1.osservatore,null);
assert.equal(sim.avvio.motoreS,null);
assert.equal(leggi(simulato.slice(0,3).join('\n')).piano1.finoARiepilogo,null);
assert.equal(leggi(simulato.slice(2).join('\n')).piano1,null);
assert.throws(()=>leggi('file vuoto'),/Nessuna data/);
assert.equal(confronta([sim,sim]).scartiDalPrimoPianoMisuratoMs[0].differenze.costruzione,0);
console.log('OK - simulazione, mezzanotte, contatore 999/0, dati mancanti, discesa successiva');

if (process.argv[2]) {
  const nomi = [
    'lg04b_camminata_20261220_003821.log',
    'lg04b_spada_20261220_004814.log',
    'lg04b_riscontro_20261220_005004.log'
  ];
  const dati = nomi.map(n=>file(path.join(process.argv[2],n)));
  assert.ok(dati.every(d=>d.chiuso));
  assert.deepEqual(dati.map(d=>d.avvio.motoreS.valore),[104.79,20.56,19.88]);
  assert.deepEqual(dati.map(d=>d.avvio.mappaS.valore),[35.933252,5.693818,5.233533]);
  const [cam,sp,ri] = dati;
  assert.equal(cam.piano1,null);
  assert.equal(cam.avvio.osservatorePrimaProfilo.totale,4);
  assert.equal(cam.avvio.osservatoreTotale.totale,222);
  assert.equal(cam.avvio.osservatoreTotale.peggioreMs,905);
  const a = sp.piano1, b = ri.piano1;
  for (const p of [a,b]) {
    assert.equal(p.osservatore,null);
    assert.equal(p.atteseFinoARiepilogo.length,4);
    assert.equal(p.finoARiepilogo.ms,p.rilascio.ms+p.costruzione.ms+p.dopoCostruzione.ms);
    assert.match(p.materialiAssenti[0].nome,/M_GolaCielo/);
    assert.equal(p.mostri.valore,34);
  }
  assert.deepEqual(a.atteseFinoARiepilogo.map(x=>x.nome).sort(),b.atteseFinoARiepilogo.map(x=>x.nome).sort());
  assert.deepEqual([a.finoARiepilogo.ms,b.finoARiepilogo.ms],[912,1831]);
  assert.deepEqual([a.primaRigaFrameDiverso.ms,b.primaRigaFrameDiverso.ms],[1378,2378]);
  assert.deepEqual([a.slotSostituiti.valore,b.slotSostituiti.valore],[143,151]);
  assert.deepEqual([a.statichePrimaDelCambio,b.statichePrimaDelCambio],[1,14]);
  assert.equal(a.storie[0].id,'cripte_statua_sale');
  assert.equal(a.storie[0].inizio.ms,174);
  assert.equal(a.storie[0].luoghiIgnorati[0].nome,'piano_lontano');
  assert.equal(a.storie[0].attese[0].nome,'SK_Umano_03_UomoAnziano');
  assert.deepEqual(b.raggiPerPadre,{M_Gola:207,Scisto:12});
  assert.deepEqual(b.foto.map(f=>f.traccia.ms),[3097,24,31,24,26,39]);
  assert.deepEqual(confronta(dati).scartiDalPrimoPianoMisuratoMs[0].differenze,
    {rilascio:5,costruzione:422,dopoCostruzione:492,finoARiepilogo:919});
  console.log('OK - riscontro sui tre registri originali LG04B, senza eseguire il gioco');
}
