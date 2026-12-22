"""Prove di lettura IT/EN. Avviare con verifica.py --browser."""
from itertools import permutations, product
import shutil

FLOW = r"""() => {
 const assert=(x,s)=>{if(!x)throw Error(pack.segment+' '+s+' '+code())};
 const buttons=()=>Array.from($('actions').querySelectorAll('button')), go=(i=0)=>buttons()[i].click();
 const keydown=(k,repeat=false)=>document.body.dispatchEvent(new KeyboardEvent('keydown',{key:k,repeat,bubbles:true,cancelable:true}));
 const seen=new Set(),visited=[], sw=()=>$(lang==='it'?'en':'it').click();
 function stop(){
  let c=current(), quote=$('quote').textContent, a=phase()==='A';
  assert(!$('stop').hidden,'stop');
  $('stop').click();assert(paused&&$('quote').dataset.id==='loc03_interrupted','sospensione');
  assert($('sheet').innerText.indexOf(quote)<0&&!$('actions').querySelector('button[data-row^="ch_"]'),'rimozione');
  sw();sw();assert(current()===c,'lingua');
  if(!a){
   keydown('e');assert(!resumeReady&&paused&&current()===c,'blocco');go();
   assert(resumeReady&&paused&&current()===c,'rientro sicuro')
  }
  assert(buttons()[0].dataset.row==='loc03_resume','nuova azione');
  go();assert(!paused&&current()===c&&$('quote').textContent===quote,'ripresa');
  visited.push(code()||'choice')
 }
 let runs=0;
 for(const l of ['it','en'])for(const opt of (pack.segment==='C17'?[0,1,2]:[0,1])){
  $(l).click();start();
  const lines=[], actions=[];
  let n=0;
  while(current()){
   assert(++n<150,'ciclo');
   const c=current(),id=code();actions.push(id||c.kind);
   if(id){
    seen.add(id);
    assert($('quote').dataset.id===id&&$('quote').textContent===tr(id),'testo');
    assert(row(id).type!=='review_only','riservato');
    if(row(id).type==='dialogue'){
     lines.push(id);keydown('e',true);assert(current()===c,'pressione tenuta');
     if(riv)stop()
    }
    if(riv&&phase()==='E'){
     keydown('e');assert(current()===c&&!$('sheet').innerText.includes('_dl_'),'input di conversazione in E')
    }
    if(riv&&/ch_03_sc_006_dl_00[24]/.test(id)){
     assert(!actions.includes('loc03_surface'),'uscita anticipata');
     $('fault').checked=true;go();
     assert(failed&&$('quote').dataset.id==='loc03_save'&&code()===id,'errore di scrittura');
     go();assert(code()==='loc03_surface'&&!failed,'nuovo tentativo')
    }else go();
   }else if(c.kind==='variant')go(pack.segment==='C17'?Number(opt===2):opt);
   else if(c.kind==='samples'){
    for(let i=0;i<c.items.length;i++){go(i);assert(code()===c.items[i],'esempio');seen.add(code());go();assert(current()===c,'ritorno')}
    go(c.items.length)
   }else if(c.kind==='choice'){
    if(riv)stop();
    assert(buttons().length===2,'numero di risposte');
    for(let i=0;i<2;i++)assert(buttons()[i].textContent===tr(c.options[i].label),'etichetta');
    if(riv){
     assert(lines.filter(x=>x.startsWith('ch_03_sc_001')).length===6,'scelta anticipata');
     if(opt===1)keydown('ArrowDown');keydown('e')
    }else go(opt);
    assert(code()===c.options[opt].items[0],'ramo')
   }else if(c.kind==='final'){
    assert(buttons().length===3&&!$('sheet').textContent.includes('loc26_freedom'),'profilo comune');
    if(opt)$('eligible').click();
    assert(buttons().length===3+opt,'idoneità');
    for(let i=0;i<3+opt;i++){
     go(i);assert(chosen===c.options[i],'selezione');go();assert(!chosen&&current()===c,'annullamento')
    }
    go(2+opt);go(1);assert(!current(),'esiti separati')
   }else throw Error('tipo sconosciuto')
  }
  assert(lines.length===new Set(lines).size,'ripetizione');
  if(riv){
   const seq=(s,ds)=>ds.map(n=>'ch_03_sc_00'+s+'_dl_00'+n);
   const target=[...seq(5,[1,2,3,4]),...seq(1,[1,2,3,4,5,6]),...seq(6,opt?[3,4]:[1,2])];
   assert(JSON.stringify(target)===JSON.stringify(lines),'battute');
   const from=actions.indexOf(seq(1,[2])[0]);
   assert(actions.slice(from+1,from+8).join(',')==='loc03_danger,loc03_warning,loc03_strike,loc03_recover,loc03_lower,loc03_rejoin,ch_03_sc_001_dl_003','pausa fra 002 e 003');
   assert(actions.at(-1)==='loc03_surface','taglio')
  }
  runs++;
 }
 assert(pack.rows.filter(r=>['dialogue','signal','prototype','warning'].includes(r.type)).every(r=>seen.has(r.id)),'testo non raggiunto');
 start();go();$('review').click();assert(current()===pack.reading_order[0],'indietro');
 return {percorsi:runs,interruzioni:visited.length,punti_distinti:[...new Set(visited)]}
}"""
LAYOUT = r"""scale=>{
 let cases=[], seen=new Set();
 function collect(list){
  for(const item of list){
   cases.push({item});
   if(item.kind==='variant'||item.kind==='samples')collect(item.items);
   if(item.kind==='choice')for(const o of item.options)collect(o.items);
   if(item.kind==='final'){
    cases.push({item,full:true});
    for(const choice of item.options)cases.push({item,choice,full:true})
   }
  }
 }
 collect(pack.reading_order);
 if(riv){
  const item='ch_03_sc_001_dl_004';
  cases.push({item,paused:true},{item,paused:true,safe:true},{item:'ch_03_sc_006_dl_002',failed:true})
 }
 $('scale').value=scale+'%';$('scale').dispatchEvent(new Event('change'));
 $('compare').open=$('help').open=true;window.scrollTo(0,0);
 const report={viste:0,errori:[],righe_max:0,altezza_max:0,oltre_schermo:0,scelte_oltre_schermo:0};
 for(const d of ['keyboard','xbox','playstation'])for(const l of ['it','en']){
  $('device').selectedIndex=['keyboard','xbox','playstation'].indexOf(d);$('device').dispatchEvent(new Event('change'));$(l).click();
  if(device!==d||lang!==l)throw Error('controlli');
  for(const c of cases){
   todo=[c.item];failed=!!c.failed;paused=!!c.paused;resumeReady=!!c.safe;chosen=c.choice||'';$('eligible').checked=!!c.full;
   render();
   const q=$('quote'),rect=q.getBoundingClientRect(), bad=[];
   if(!q.textContent.trim())bad.push('vuoto');
   if(!paused&&!failed&&code()&&q.textContent!==tr(code()))bad.push('testo');
   if(q.dataset.id)seen.add(q.dataset.id);
   for(const a of document.querySelectorAll('[data-row]'))seen.add(a.dataset.row);
   if(!paused&&!failed&&c.item.kind==='choice'&&Array.from($('actions').querySelectorAll('button')).at(-1).getBoundingClientRect().bottom>innerHeight) report.scelte_oltre_schermo++;
   if($('mapping').querySelector('kbd').textContent!==({keyboard:'E',xbox:'X',playstation:'□'})[d])bad.push('glifo');
   if(!document.querySelectorAll('kbd').length||Array.from(document.querySelectorAll('kbd')).some(x=>!x.textContent.trim()||/�|undefined/.test(x.textContent)))bad.push('tasto vuoto');
   if(['loc03_warning','loc03_strike'].includes(code())){
    const vals=Array.from($('count').querySelectorAll('kbd')).map(x=>x.textContent);
    if(vals.join()!==({keyboard:'Q,F,Mouse 1,Mouse 2',xbox:'B,LB,RB,RT',playstation:'○,L1,R1,R2'})[d])bad.push('difesa')
   }
   for(const el of document.querySelectorAll('header,main,footer,#present,#quote,#actions,button,button span,.entry,#mapping,.toolbar,label,.cluster,#who,#count,#extra,kbd')){
    if(el.clientWidth&&el.scrollWidth>el.clientWidth+1)bad.push(el.id||el.className||el.tagName)
   }
   if(document.documentElement.scrollWidth>innerWidth||rect.left<0||rect.right>innerWidth+1||q.scrollHeight>q.clientHeight+1)bad.push('ritaglio');
   if(bad.length&&report.errori.length<6)report.errori.push([code()||c.item.kind,l,d,bad]);
   report.viste++;report.righe_max=Math.max(report.righe_max,Math.round(rect.height/parseFloat(getComputedStyle(q).lineHeight)));report.altezza_max=Math.max(report.altezza_max,Math.round(rect.height));
   if(rect.bottom>innerHeight)report.oltre_schermo++
  }
 }
 const missing=pack.rows.filter(r=>!['review_only','command','prompt'].includes(r.type)&&!seen.has(r.id));
 if(missing.length)throw Error('assenti '+missing.map(r=>r.id));
 return report
}"""
VEYR_FLOW = r"""([locale, order, branch]) => {
 const ok=(v,msg)=>{if(!v)throw new Error(state.page+' / '+msg)};
 $('restart').click();$(locale).click();
 const move=(expected,index=0)=>{
  ok(state.page===expected,'atteso '+expected);
  const el=$('actions').querySelectorAll('button')[index];ok(el,'azione '+index);
  el.click()
 };
 const fail=(expected)=>{
  const before=JSON.stringify(state);
  $('fault').checked=true;move(expected);
  ok(state.error&&JSON.stringify({...state,error:false})===before,'errore di scrittura');
  ok($('quote').innerText===tr('pd2_save_failed'),'testo errore');
  move(expected);ok(!state.error,'riprova')
 };
 const visible=()=>$('reading').innerText+' '+$('sheet').innerText+' '+$('hero').innerText;
 const early=()=>ok(!/noah|fratell|brother|cavallino|toy horse|bambino|child/i.test(visible()),'anticipo');
 const series=(s,n)=>{for(let k=1;k<=n;k++){if(s!=='I')early();move(s+k)}};
 early();move('start');series('E',5);move('corridor');series('F',2);
 ok($('quote').innerText===tr('pd2_rain'),'pioggia');move('weather');move('gear');
 ok($('quote').innerText===tr('pd2_lamp'),'lampada');move('bunk');series('G',5);
 move('rest',1);move('look');move('jug');move('rest');move('check',1);
 ok(!state.night&&!state.house,'annullamento');move('rest');fail('check');early();
 ok(state.night&&!state.house,'alba');
 $('fault').checked=true;move('door');early();ok(state.error&&!state.house,'porta chiusa');
 move('door');ok(state.house&&!state.meeting&&!state.final,'casa');
 ok(visible().includes(tr('pd2_arrival'))&&visible().includes(tr('pd2_theme')),'ingresso e musica');
 move('arrival');ok(!/Noah/i.test(visible()),'nome prematuro');series('I',7);
 move('kneel');move('I8');fail('I9');
 ok(state.meeting&&!state.found.length,'0/3');
 for(let i=0;i<3;i++){
  const item=order[i], x='JKL'.indexOf(item), n=1+2*x;
  ok(!$('reading').innerText.includes(tr('pd2_answer'))&&!state.final,'risposta prematura');
  move('room',x);ok($('quote').innerText===tr(items[item]+'_text'),'testo reperto');
  move(item);move(item+n,1);ok(state.found.length===i,'annullamento oggetto');
  move('room',x);move(item);move(item+n);
  if(i===2){$(locale==='it'?'en':'it').click();ok(state.found.join('')===order.slice(0,2),'cambio lingua');$(locale).click()}
  fail(item+(n+1));ok(state.found.join('')===order.slice(0,i+1),'insieme');
  if(i===0)for(let k=0;k<3;k++){
   move('room',x);move(item);move(item+n);move(item+(n+1));
   ok(state.found.length===1&&state.page==='room','rilettura')
  }
 }
 ok(!state.final&&state.found.length===3,'3/3');move('ready');move('M7');
 ok($('actions').querySelectorAll('button').length===2,'due opzioni');move('M8',branch);
 ok(state.branch===(branch?'B':'A'),'ramo');move(branch?'M10':'M9');
 ok(!state.final&&$('quote').innerText===tr('ch_02_sc_007_dl_011'),'convergenza');fail('M11');
 ok(state.final&&state.page==='done'&&!$('actions').querySelector('button'),'chiusura singola');
 return true
}"""

VEYR_LAYOUT = r"""([scale,devices,locales])=>{
 $('scale').value=scale+'%';$('scale').dispatchEvent(new Event('change'));
 const report={checked:0,overflow:[],maxLines:0,longest:'',maxQuoteHeight:0,aboveFold:0};
 $('compare').open=true;$('help').open=true;
 for(const d of devices)for(const l of locales){
  device=d;lang=l;
  const cases=Object.keys(book).map(page=>({page})).concat(
    [{page:'room',found:['L','J']},{page:'M11',error:true},{page:'K4',found:['K']}]);
  for(const entry of cases){
   state={...initial(),...entry};render();
   report.checked++;
   const quote=$('quote'),rect=quote.getBoundingClientRect();
   const lines=Math.round(rect.height/parseFloat(getComputedStyle(quote).lineHeight));
   if(lines>report.maxLines){report.maxLines=lines;report.longest=entry.page+' '+l}
   report.maxQuoteHeight=Math.max(report.maxQuoteHeight,Math.round(rect.height));
   if(rect.bottom<=innerHeight) report.aboveFold++;
   const bad=Array.from(document.querySelectorAll('header,main,footer,#present,#quote,#actions,button,button span,.entry,#mapping,.toolbar,label,.cluster,#who,#count,#extra'))
    .filter(x=>x.clientWidth && x.scrollWidth>x.clientWidth+1).map(x=>x.id||x.className||x.tagName);
   const nodes=document.createTreeWalker($('reading'),NodeFilter.SHOW_TEXT);
   while(nodes.nextNode()){
    const n=nodes.currentNode;
    for(const word of n.nodeValue.matchAll(/\S+/gu)){
     const range=document.createRange();
     range.setStart(n,word.index); range.setEnd(n,word.index+word[0].length);
     if(range.getClientRects().length>1)bad.push(word[0]);
    }
   }
   if(document.documentElement.scrollWidth>innerWidth||bad.length||rect.width>innerWidth*.91||rect.left<0||rect.right>innerWidth+1)
     report.overflow.push([entry.page,d,l,bad]);
  }
 }
 return report
}"""


def check_home(frame):
    for lang, order, choice in product(('it', 'en'), permutations('JKL'), (0, 1)):
        assert frame.evaluate(VEYR_FLOW, [lang, ''.join(order), choice])
    return {'percorsi': 24, 'interruzioni': 0}


def check_size(page, frame, group, w, h, size):
    # The outer selector occupies 60 CSS pixels above the reader.
    page.set_viewport_size({'width': w, 'height': h + 60})
    assert frame.evaluate('[innerWidth, innerHeight]') == [w, h]
    if group == '02-E-M':
        args = [size, ['keyboard', 'xbox', 'playstation'], ['it', 'en']]
        old = frame.evaluate(VEYR_LAYOUT, args)
        assert not old['overflow'], (group, w, size, old['overflow'][:1])
        return {
            'viste': old['checked'], 'righe_max': old['maxLines'],
            'oltre_schermo': old['checked'] - old['aboveFold']
        }
    report = frame.evaluate(LAYOUT, size)
    assert not report.pop('errori'), (group, w, h, size)
    return report


def run(html, groups):
    from playwright.sync_api import sync_playwright
    issues = []
    results = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=shutil.which('chromium') or shutil.which('google-chrome')
        )
        page = browser.new_page(offline=True, viewport={'width': 320, 'height': 568})
        page.on('pageerror', lambda e: issues.append(str(e)))
        page.on('request', lambda r: issues.append(r.url))
        page.on('console', lambda m: issues.append(m.text) if m.type == 'error' else None)
        page.set_content(html)
        assert page.locator('#pick option').count() == 32
        assert page.evaluate('document.documentElement.scrollWidth <= 320')
        assert page.locator('#pick').input_value() == '03-Riven'
        for group in groups:
            page.locator('#pick').select_option(group)
            area = page.frame_locator('iframe')
            area.locator('#quote').wait_for(timeout=5000)
            frame = page.frames[-1]
            frame.wait_for_function(
                "g => typeof pack !== 'undefined' && pack.segment === g",
                arg=group, timeout=5000
            )
            assert frame.locator('audio,video').count() == 0
            if group == '02-E-M':
                paths = check_home(frame)
            else:
                paths = frame.evaluate(FLOW)
            report = {'sequenze': paths, 'layout': {}}
            sizes = [(320, 568, [100, 125, 150, 200]), (360, 640, [100, 200]),
                     (1280, 720, [100])]
            if group == '02-E-M':
                sizes = [(w, h, [100, 125, 150, 200]) for w, h in
                         [(320, 568), (360, 640), (568, 320), (1280, 720), (1920, 1080)]]
            for w, h, scales in sizes:
                for size in scales:
                    report['layout'][f'{w}x{h}@{size}'] = check_size(
                        page, frame, group, w, h, size
                    )
            assert not issues, issues[:2]
            results[group] = report
            print('PASS', group, paths['percorsi'], 'percorsi', flush=True)
        version = browser.version
        browser.close()
    assert not issues, issues[:2]
    return {'chromium': version, 'segmenti': results}
