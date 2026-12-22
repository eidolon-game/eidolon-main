// Sample just the pinned drawing function. No game, browser, DOM or external input.
import { readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { runInNewContext } from 'node:vm';
import assert from 'node:assert/strict';

const root = new URL('../../Studio/Tools/web/first-descent/', import.meta.url);
const text = readFileSync(new URL('src/art.js',root),'utf8');
const sha = createHash('sha256').update(text).digest('hex');
assert.equal(sha, 'afb79fecb2e2fe7d13c6c435f83dcca8550fd4e9b9baf81e05d5f61629f65982');
assert.ok(readFileSync(new URL('dist/index.html',root),'utf8').includes(text.trim()));
const torch = text.slice(text.indexOf('function torch('),text.indexOf('function pier('));
const rand = text.split('\n').find(s=>s.startsWith('const rand='));
assert.ok(text.includes('[5.5,-.3]') && text.includes('torch(x,y,t,.86);'));
let calls;
const context = {c:{restore(){}}};
for(const name of ['local','shadow','rect','path','oval','glow']){
  context[name] = (...args)=>calls.push([name,...args]);
}
const sample = runInNewContext('const sin=Math.sin;'+rand+'\n'+torch+'\ntorch',context);
function capture(t){
  calls = [];
  sample(5.5,-.3,t,.86);
  const shapes = name=>calls.filter(([key])=>key===name).map(row=>row.slice(1));
  const tips=shapes('path').slice(1).map(([color,pts])=>pts);
  const [core,...sparks]=shapes('oval').map(([color,x,y,w,h])=>[x,-y,w,h]);
  assert.equal(tips.length,3);
  assert.equal(sparks.length,6);
  return {t,tips,core,sparks,glows:shapes('glow'),calls};
}
const frames=Array.from({length:76},(_,i)=>capture(i/24));
const cycle=frames.map((_,i)=>capture(i*Math.PI/75));
const {calls:support}=frames[0];
const phase=frames[0].sparks.map(p=>p[1]-1.52);
const strip=rows=>rows.map(({calls,...data})=>data);
console.log(JSON.stringify({sha,phase,support,frames:strip(frames),cycle:strip(cycle)}));

// A direct vector transcription of the Canvas commands, separate from the GLB study.
if(process.argv[2]){
  const keys=[0,5,9,14,20];
  const layers=[];
  const defs=[];
  for (const [j,i] of keys.entries()){
    const scene=[];
    const rect=(color,x,y,w,h)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${color}"/>`;
    const oval=(color,x,y,w,h)=>`<ellipse cx="${x}" cy="${y}" rx="${w}" ry="${h}" fill="${color}"/>`;
    for(const [op,...p] of frames[i].calls){
      if(op==='rect') scene.push(rect(...p));
      if(op==='path') scene.push(`<polygon fill="${p[0]}" points="${p[1].join(' ')}"/>`);
      if(op==='oval') scene.push(oval(...p));
      if(op==='shadow') scene.push(oval('#0006',0,0,.4,.072),oval('#0008',0,0,.24,.048));
      if(op==='glow'){
        const [x,y,r,c]=p;
        const id='g'+defs.length;
        defs.push(`<radialGradient id="${id}"><stop stop-color="${c.slice(0,7)}" stop-opacity="${c.length===9?136/255:1}"/><stop offset="1" stop-color="${c.slice(0,7)}" stop-opacity="0"/></radialGradient>`);
        scene.push(oval('url(#'+id+')',x,y,r,r));
      }
    }
    layers.push(`<svg x="${j*304+12}" y="70" width="296" height="448" overflow="hidden">
       <g transform="translate(148 416) scale(160)">${scene.join('')}</g>
       <text x="15" y="28" fill="#f5dec2" font-size="17">${(i/24).toFixed(3)} s</text></svg>`);
  }
  writeFileSync(process.argv[2],`<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="536" font-family="DejaVu Sans" font-weight="bold">
    <defs>${defs.join('')}</defs><rect width="100%" height="100%" fill="#101b22"/>
    <text x="24" y="43" font-size="23" fill="#f5dec2">PRIMA DISCESA   /   TORCIA   ·   PROFILO 2D</text>
    <text x="1508" y="43" font-size="16" fill="#99cacd" text-anchor="end">art.js   /   torch(5.5, −0.3, t, 0.86)</text>
    ${layers.join('')}</svg>`);
}
