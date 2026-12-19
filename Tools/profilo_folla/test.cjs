'use strict';
const assert = require('node:assert/strict');
const analizza = require('./leggi.cjs');
const log = [
  'Waiting for skinned assets (SK_Umano_01)',
  '[CAMMINATA] 6 tappe, parto da (0,0)',
  '[OSSERVA] ProfileGPU prova',
  'GPU Profile for Frame 123',
  '- Frame Time : 8.00ms',
  '┃ dati ┃ 12 │ 0 │ 7 │ 3 │ 10% │ 0.8 ms ┃ SlateUI Title = GPU Visualizer',
  'FlushRenderingCommands called recursively!',
  '[OSSERVA] SCATTO 71 ms',
  'FlushAsyncLoading(88)',
  'LogStats: -- 120 frames, average --',
  'LogStats:   0.500ms (   0)  -  Flush Async Loading GT - STAT',
  ''
].join('\r\n');
const obs = [
  '[  1.0s] ProfileGPU prova',
  '[  1.4s] SCATTO 71 ms',
  '[  4.0s] SCATTO 71 ms',
  '[ 10.0s] === 10 s: 24 fps medi, 99% sotto 71 ms, peggiore 900 ms, scatti >50 ms: 3 (totale 3), popping totale 0',
  '[ 12.0s] SCATTO 99 ms',
  '[ 12.1s] SCATTO 5'
].join('\n');
const r = analizza(log,obs);
assert.equal(r.riepilogo.totale,3);
assert.equal(r.riepilogo.senzaDettaglio,1);
assert.equal(r.riepilogo.recordMs,900);
assert.equal(r.riepilogo.dettagliDopoFine,1);
assert.equal(r.atteseCorpi[0].cammino,false);
assert.equal(r.caricamenti[0].id,88);
assert.deepEqual(r.strumenti[0].scattiDettagliati,[71]);
assert.equal(r.strumenti[0].rigaLog,3);
assert.equal(r.gpu[0].visualizzatore.ms,0.8);
assert.equal(r.gpu[0].flushRicorsivi,1);
assert.equal(r.dump[0].tempi[0].ms,0.5);
assert.equal(r.avvisi.length,1);
assert.equal(analizza('','').finestre.length,0);
console.log('OK - dati sintetici, nessun accesso ai registri del gioco');
