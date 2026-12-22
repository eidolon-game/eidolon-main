// Sample just the pinned drawing function. No game, browser, DOM or external input.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { runInNewContext } from 'node:vm';
import assert from 'node:assert/strict';

const root = new URL('../../Studio/Tools/web/first-descent/', import.meta.url);
const text = readFileSync(new URL('src/art.js',root),'utf8');
const sha = createHash('sha256').update(text).digest('hex');
assert.equal(sha, 'afb79fecb2e2fe7d13c6c435f83dcca8550fd4e9b9baf81e05d5f61629f65982');
assert.ok(readFileSync(new URL('dist/index.html',root),'utf8').includes(text.trim()));
// Only this loop draws the 26 moving flecks. Exclude marker, screen warp and logic.
const start=text.indexOf('for(let i=0;i<26;i++){',text.indexOf('local(25,0,1)'));
const end=text.indexOf('marker(0,-1.28',start);
assert(start>0 && end>start);
const rand=text.split('\n').find(s=>s.startsWith('const rand='));
const sample=runInNewContext('const {sin,cos}=Math;'+rand+
  '\n(t,oval)=>{'+text.slice(start,end)+'}',Object.create(null));
const frames=Array.from({length:81},(_,i)=>{
  const calls=[];
  sample(i/25,(color,x,y,w,h)=>{
    assert.equal(color,'#d4ffffdc');
    calls.push([x,-y,w,h]);
  });
  assert.equal(calls.length,26);
  return calls;
});
console.log(JSON.stringify({sha,frames}));
