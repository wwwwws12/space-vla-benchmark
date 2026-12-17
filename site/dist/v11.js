(() => {
 'use strict';
 const zh=document.documentElement.lang==='zh-CN';
 const t=(en,cn)=>zh?cn:en;
 const all=(q,el=document)=>[...el.querySelectorAll(q)];
 const $=(q,el=document)=>el.querySelector(q);
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const url=new URL(location.href);
 if(document.body.classList.contains('sv-board')){
   const target=new URL(zh?'../index.zh-CN.html':'../index.html',url);
   if(url.searchParams.get('light')==='second')target.searchParams.set('light','second');
   target.hash=url.hash==='#submit'?'submit':'leaderboard';
   location.replace(target.href);
   return;
 }
 const animate=(el,frames,delay=0,duration=460)=>{
   if(reduced.matches||!el.animate)return;
   el.animate(frames,{duration,delay,easing:'cubic-bezier(.16,1,.3,1)',fill:'backwards'});
 };
 const intro=(el)=>animate(el,[{opacity:.3,transform:'translateY(7px)'},{opacity:1,transform:'none'}],0,320);
 const press=(list,fn)=>list.forEach(x=>x.setAttribute('aria-pressed',String(fn(x))));
 const play=$('#route-play'),seek=$('#route-seek'),cam=$('#camera-mark'),output=$('#route-view output');
 let trail,dist,fraction=.16,raf=0,played=false;
 const drawing=$('.atlas-map');
 const indicator=document.createElement('span');
 indicator.className='route-indicator';
 drawing.append(indicator);
 let keyNow='',lastState='';
 function draw(v){
   fraction=Math.max(0,Math.min(1,v));
   const x=dist*fraction,a=trail.getPointAtLength(x),b=trail.getPointAtLength(Math.min(dist,x+1)),c=trail.getPointAtLength(Math.max(0,x-1));
   const angle=Math.atan2(b.y-c.y,b.x-c.x)*180/Math.PI;
   cam.setAttribute('transform','translate('+a.x+' '+a.y+') rotate('+angle+')');
   trail.style.strokeDashoffset=dist-x;
   seek.value=Math.round(fraction*1000);
   const label=Math.round(fraction*100)+'%';
   const inside=keyNow!=='C'&&Math.hypot(a.x-416,a.y-120)<58;
   const state=inside?t('Inside radius','成功区内'):keyNow==='C'?t('Target absent','目标缺席'):t('Outside radius','成功区外');
   if(state!==lastState){
     drawing.classList.toggle('within',inside);indicator.textContent=state;lastState=state;
   }
   output.textContent=label;seek.setAttribute('aria-valuetext',label+' · '+state);
 }
 function stop(){
   cancelAnimationFrame(raf);raf=0;
   play.setAttribute('aria-label',t('Play route','播放路线'));
   $('path',play).setAttribute('d','M5 2L18 10L5 18Z');
 }
 function start(){
   stop();played=true;
   if(fraction>.999)draw(0);
   const origin=performance.now()-fraction*6300;
   play.setAttribute('aria-label',t('Pause','暂停'));
   $('path',play).setAttribute('d','M4 2H8V18H4ZM12 2H16V18H12Z');
   function tick(stamp){draw((stamp-origin)/6300);if(fraction<1)raf=requestAnimationFrame(tick);else stop()}
   raf=requestAnimationFrame(tick);
 }
 function family(k,user){keyNow=k;
   stop();
   const group=$('[data-scene="'+k+'"]');
   all('[data-scene]').forEach(x=>x.style.display=x===group?'block':'none');
   press(all('[data-family]'),x=>x.dataset.family===k);
   all('[data-explain]').forEach(x=>x.hidden=x.dataset.explain!==k);
   $('#goal-mark').style.display=k==='C'?'none':'block';
   $('.atlas-key span:nth-child(2)').hidden=k==='C';
   trail=$('[data-path]',group);dist=trail.getTotalLength();
   trail.style.strokeDasharray=dist+' '+dist;
   draw(user&&!reduced.matches?0:.62);
   if(user){played=true;intro(drawing);if(!reduced.matches)start()}
 }
 all('[data-family]').forEach(btn=>{
   const key=btn.dataset.family,name=$('span',btn).textContent;
   btn.setAttribute('aria-label',key+' · '+name+' · '+$('strong',btn).textContent);
   const b=$('b',$('[data-explain="'+key+'"]'));b.textContent=key+' · '+name+' / '+b.textContent;
   btn.addEventListener('click',()=>family(key,true));
 });
 family('A',false);
 play.addEventListener('click',()=>raf?stop():start());
 seek.addEventListener('input',()=>{played=true;stop();draw(Number(seek.value)/1000)});
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
 reduced.addEventListener('change',stop);
 if('IntersectionObserver' in window)new IntersectionObserver(entries=>{
  if(!entries[0].isIntersecting)stop();
  else if(!played&&!reduced.matches){draw(0);start()}
 },{threshold:.55}).observe(drawing);
 function bars(el){
   all('.sv-plot',el).forEach((x,i)=>{
     const line=$('i',x),point=$('b',x);
     const pivot=(parseFloat(point.style.left)-parseFloat(line.style.left))/parseFloat(line.style.width);
     if(Number.isFinite(pivot))line.style.setProperty('--pivot',pivot*100+'%');
     animate(line,[{transform:'scaleX(.01)'},{transform:'scaleX(1)'}],35*i);
     animate(point,[{transform:'scale(0)'},{transform:'scale(1)'}],35*i,320);
   });
   all('tbody tr',el).forEach((row,i)=>all('.rank-val i',row).forEach(x=>animate(x,[{transform:'scaleX(0)'},{transform:'scaleX(1)'}],i*28)));
 }
 function selectLight(k,user){
   press(all('[data-lit]'),x=>x.dataset.lit===k);
   all('[data-panel]').forEach(panel=>{
     panel.hidden=panel.dataset.panel!==k;
     if(!panel.hidden&&user){intro(panel);bars(panel)}
   });
   const link=$('[data-language]'),attr=new URL(link.href);
   if(k==='second')attr.searchParams.set('light',k);else attr.searchParams.delete('light');
   link.href=attr.href;
   compare(k);
   if(user){
     const next=new URL(location.href);
     if(k==='second')next.searchParams.set('light',k);else next.searchParams.delete('light');
     history.replaceState(history.state,'',next);
   }
 }
 all('[data-lit]').forEach(b=>b.addEventListener('click',()=>selectLight(b.dataset.lit,true)));
 all('.sv-chart button').forEach(btn=>{
   const panel=btn.closest('[data-panel]');
   btn.addEventListener('click',()=>{
     press(all('.sv-chart button',panel),b=>b===btn);
     const readout=$('.atlas-readout',panel);
     readout.textContent=$('span',btn).textContent+' · '+btn.dataset.counts;
     intro(readout);
   });
 });
 all('.rank-val i').forEach(bar=>bar.style.setProperty('--fraction',parseFloat(bar.style.getPropertyValue('--pct'))/100));
 all('.rank-table table').forEach(table=>{
   const head=all('thead th',table),body=$('tbody',table);
   const rows=all('tr',body);
   head.forEach((th,i)=>{
     if(i<2)return;
     const btn=document.createElement('button');
     btn.textContent=th.textContent;btn.type='button';th.replaceChildren(btn);
     if(i===2)th.setAttribute('aria-sort','descending');
     btn.addEventListener('click',()=>{
       const asc=th.hasAttribute('aria-sort')?th.getAttribute('aria-sort')==='descending':i>=4;
       head.forEach(h=>h.removeAttribute('aria-sort'));
       th.setAttribute('aria-sort',asc?'ascending':'descending');
       const num=row=>parseFloat(row.cells[i].textContent);
       const before=new Map(rows.map(row=>[row,row.getBoundingClientRect().top]));
       [...rows].sort((a,b)=>(asc?1:-1)*(num(a)-num(b))).forEach((row,j)=>{
         body.append(row);row.cells[0].textContent=String(j+1).padStart(2,'0');
       });
       rows.forEach(row=>animate(row,[{transform:'translateY('+(before.get(row)-row.getBoundingClientRect().top)+'px)'},{transform:'none'}],0,390));
     });
   });
 });
 let measure=0,illumination='baseline';
 const options=all('[data-measure]');
 function compare(light){
   illumination=light;
   press(options,b=>Number(b.dataset.measure)===measure);
   const opt=options[measure];
   $('#measure-note').textContent=opt.dataset.note;
   all('.policy-row').forEach(row=>{
     const label=row.dataset.values.split(' ')[(light==='second'?4:0)+measure];
     const bar=$('.track i',row);
     const empty=label==='NA';
     row.classList.toggle('unmeasured',empty);
     bar.parentElement.hidden=empty;
     bar.style.width=empty?'0%':(100*parseFloat(label)/(measure===3?30:100))+'%';
     $('.measure-label',row).textContent=opt.textContent;
     $('.policy-value strong',row).textContent=empty?t('Not evaluated','未评测'):label;
   });
 }
 options.forEach(button=>button.addEventListener('click',()=>{
   measure=Number(button.dataset.measure);
   compare(illumination);
 }));
 if('IntersectionObserver' in window){
   const appear=new IntersectionObserver(entries=>{
    if(!entries[0].isIntersecting)return;
    all('.policy-row').forEach((row,i)=>{
       animate($('.track i',row),[{transform:'scaleX(0)'},{transform:'scaleX(1)'}],i*36,650);
       animate($('.policy-name img',row),[{opacity:0,transform:'translateY(6px)'},{opacity:1,transform:'none'}],i*36);
    });
    appear.disconnect();
   },{threshold:.12});appear.observe($('#policy-comparison'));
 }
 const scopes=all('[data-scope]');
 function showScope(scope,fromGraph=false){
   press(scopes,b=>b.dataset.scope===scope);
   all('[data-evidence]').forEach(group=>{
     group.hidden=scope!=='all'&&group.dataset.evidence!==scope;
     if(!group.hidden&&!fromGraph)intro(group);
   });
 }
 scopes.forEach(b=>b.addEventListener('click',()=>showScope(b.dataset.scope)));
 all('[data-go]').forEach(a=>a.addEventListener('click',()=>showScope(a.dataset.go,true)));
 function routeAnchor(){
   if(['#stop-timing','#st-caption'].includes(location.hash)){
     showScope('all',true);$('#v11-method').scrollIntoView({block:'start',behavior:'instant'});
   }
 }
 window.addEventListener('hashchange',routeAnchor);routeAnchor();

 selectLight(url.searchParams.get('light')==='second'?'second':'baseline',false);
 if('IntersectionObserver' in window){
  const observer=new IntersectionObserver(entries=>entries.forEach(e=>{
    if(e.isIntersecting){bars(e.target);observer.unobserve(e.target)}
  }),{threshold:.1});
  all('.sv-chart,.rank-table').forEach(el=>observer.observe(el));
 }
})();
