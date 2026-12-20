'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {analizza}=require('./carichi.cjs');
const righe=[
  '[2026.12.20-23.59.58:012][  0][LG_CARICHI] da=1 a=9999 limite=2048',
  '[2026.12.20-23.59.58:022][  1][CAMMINATA] 6 tappe, parto da (0,0)',
  '[2026.12.20-23.59.59:940][999]LogStreaming: Display: FlushAsyncLoading(54): 1 QueuedPackages, 0 AsyncPackages',
  '[2026.12.21-00.00.00:119][  0][OSS_SCATTO] frame=2000 ms=178.13 t=67.123 x=4 y=-8 z=50',
  '[2026.12.21-00.00.00:121][  0][OSSERVA] SCATTO 178 ms a (4,-8,50)',
  '[2026.12.21-00.00.00:121][  0][CAMMINATA] FINE: tappe raggiunte 6 su 6, blocchi 0',
  '[2026.12.21-00.00.00:130][  1][LG_CARICO] frame=999 tipo=sync costo_us=2.00 rva=80 nome=/Game/Altro',
  '[2026.12.21-00.00.00:130][  1][LG_CARICO] frame=1999 tipo=sync costo_us=4.01 rva=ff1,aa nome=/Game/Prova',
  '[2026.12.21-00.00.00:131][  1][LG_CARICO] frame=2000 tipo=flush costo_us=1.00 rva=- nome=-',
  '[2026.12.21-00.00.00:132][  1][LG_CARICHI] registrati=3 scartati=0',
  '[2026.12.21-00.00.00:133][  1]Log file closed'
];
const sim=analizza(righe.join('\r\n'),'simulato','ff1 -> Gioco::Prendi Gioco.cpp:82\naa -> ?');
assert.equal(sim.conteggi.dettagli,1);
assert.deepEqual(sim.dettagli[0].richiestePrecedente,[8]);
assert.deepEqual(sim.dettagli[0].richiesteCorrente,[9]);
assert.equal(sim.dettagli[0].flushEntro1s[0].deltaLogMs,-179);
assert.equal(sim.sonda.richieste[1].chiamanti[0].simbolo,'Gioco::Prendi Gioco.cpp:82');
assert.equal(sim.sonda.richieste[1].chiamanti[1].simbolo,null);
assert.equal(sim.sonda.richieste[2].pacchetto,null);
assert.equal(sim.sonda.richieste[2].chiamanti.length,0);
assert.ok(analizza(righe.slice(0,8).join('\n')).avvisi.some(x=>x.startsWith('Traccia incompleta')));
assert.ok(analizza(righe.join('\n').replace('scartati=0','scartati=7')).avvisi.some(x=>x.startsWith('Traccia incompleta')));
console.log('OK: dati simulati, mezzanotte, simboli, richieste multiple, coda troncata');
if (process.argv[2]) {
  const lg=analizza(fs.readFileSync(process.argv[2],'utf8'));
  assert.equal(lg.chiuso,true);
  assert.deepEqual(lg.controllo,{arrivi:6,tappe:6,blocchi:0});
  assert.equal(lg.avvio.motoreS.valore,310.07);
  assert.equal(lg.avvio.mappaS.valore,64.242157);
  assert.equal(lg.residuoPrimaMappaMs,229730);
  assert.equal(lg.avvio.osservatoreTotale.totale,77);
  assert.deepEqual(lg.conteggi,{dettagli:77,oltre100:31,oltre250:14,oltre400:8,
    durataFrameLentiMs:11152.65,righeFlush:46,scattiConFlushEntro1s:19});
  assert.equal(lg.sonda.attiva,null);
  assert.equal(lg.sonda.richieste.length,0);
  const frame=n=>lg.dettagli.find(v=>v.frame===n);
  assert.deepEqual([1281,1282,1284,1285,1286,8254,8351].map(n=>frame(n).ms),
    [413.13,474.19,319.23,503.14,376.44,490.30,486.73]);
  assert.equal(frame(1283),undefined);
  assert.deepEqual(frame(1282).flushEntro1s.map(x=>[x.id,x.deltaLogMs]),[['1004',-10],['1005',15]]);
  assert.equal(frame(1284).flushEntro1s.find(x=>x.id==='1005').deltaLogMs,-321);
  assert.equal(frame(8254).flushEntro1s.length+frame(8351).flushEntro1s.length,0);
  console.log('OK: registro reale LG09, nessuna attribuzione inventata');
}
