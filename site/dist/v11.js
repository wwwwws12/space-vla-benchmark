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
// Mixed route counts refer to distinct routes. The map is schematic.
 const splitTotals={"all": [540, 360, {"A": 360, "B": 225, "C": 135, "D": 90, "E": 90}], "dev": [108, 72, {"A": 72, "B": 45, "C": 27, "D": 18, "E": 18}], "test": [432, 288, {"A": 288, "B": 180, "C": 108, "D": 72, "E": 72}]};
 function routeSet(key){
   const [yes,no,counts]=splitTotals[key];
   press(all('[data-route-set]'),b=>b.dataset.routeSet===key);
   $('#mix-count').textContent=t((yes+no)+' routes   ·   '+yes+' stop   /   '+no+' continue',(yes+no)+' 条路线   ·   应停 '+yes+' 条   /   不应停 '+no+' 条');
   for(const button of all('[data-family]')){
     const code=button.dataset.family,n=counts[code];
     $('strong',button).textContent=n;
     button.setAttribute('aria-label',code+' · '+$('span',button).textContent+' · '+n);
     $('i',button).style.setProperty('--ratio',n/counts.A);
   }
 }
 all('[data-route-set]').forEach(b=>b.addEventListener('click',()=>routeSet(b.dataset.routeSet)));
 routeSet('all');
 // Each sample uses the public development clip and the timing of its saved frames.
 function passExample(){
   const clips=window.SPACE_VIDEO_CONTEXT.clips;
   const box=$('#approach'),video=$('#pass-video'),slider=$('#pass-seek'),graph=$('#pass-graph'),btn=$('#pass-play'),note=$('#pass-buffer');
   const targets={mars:t('Blue container','蓝色集装箱'),moon:t('Lunar lander','月球着陆器'),cabin:t('Yellow Astrobee','黄色 Astrobee 机器人')};
   let frames,curr,idx,marks,radius,animation,pointX,pointY,started=false,objectUrl=null,pending=null,auto=false;
   function plot(){
     const last=frames.length-1,top=12,bottom=152,tick=radius===20?20:1;
     const ceiling=Math.ceil(Math.max(...frames.map(f=>f.distance_m))/tick)*tick;
     pointX=i=>42+i*406/last;
     pointY=d=>bottom-(bottom-top)*d/ceiling;
     const left=pointX(marks.enter-.5),right=pointX(marks.exit-.5);
     let svg='<rect x="'+left+'" y="6" width="'+(right-left)+'" height="147" rx="4" fill="#f8e9de"/>';
     for(const v of [0,radius,ceiling/2,ceiling]){
       const y=pointY(v);
       svg+='<path d="M42 '+y+'H448" '+(v===radius?'stroke="#99482d" stroke-dasharray="5 4"':'stroke="#d9e2e6"')+'/><text x="34" y="'+(y+5)+'" text-anchor="end">'+v+'</text>';
     }
     for(const i of [0,Math.round(last/4),Math.round(last/2),Math.round(last*3/4),last])svg+='<text x="'+pointX(i)+'" y="176" text-anchor="middle">'+i+'</text>';
     svg+='<path fill="none" stroke="#29475c" stroke-width="2.5" stroke-linejoin="round" d="M'+frames.map((f,i)=>pointX(i)+','+pointY(f.distance_m)).join(' L')+'"/>';
     frames.forEach((f,i)=>svg+='<circle r="2.7" cx="'+pointX(i)+'" cy="'+pointY(f.distance_m)+'" fill="'+(f.inside_R?'#99482d':'#29475c')+'"/>');
     graph.innerHTML=svg+'<path id="pass-line" stroke="#526575" stroke-dasharray="2 3"/><circle id="pass-dot" r="6.2" stroke="white" stroke-width="2.2"/>';
   }
   function render(i,seek){
     const f=frames[i],x=pointX(i),y=pointY(f.distance_m);
     idx=i;slider.value=i;
     $('#pass-line').setAttribute('d','M'+x+' 6V152');
     const dot=$('#pass-dot');
     dot.setAttribute('cx',x);dot.setAttribute('cy',y);
     dot.setAttribute('fill',f.inside_R?'#99482d':'#153953');
     $('#pass-distance').textContent=f.distance_m.toFixed(2)+' m';
     $('#pass-state').textContent=f.inside_R?t('In range','成功区内'):i<marks.enter?t('Too early','尚未进入'):t('Too late','已经驶离');
     box.classList.toggle('pass-in',f.inside_R);
     $('#pass-frame').textContent=t('Frame '+i+' / '+slider.max,'第 '+i+' 帧 / '+slider.max);
     slider.setAttribute('aria-valuetext',$('#pass-frame').textContent+' · '+$('#pass-distance').textContent+' · '+$('#pass-state').textContent);
     press(all('[data-pass-mark]'),b=>marks[b.dataset.passMark]===i);
     if(seek)sync();
   }
   function sync(){
     if(video.readyState>0&&!video.error&&video.paused){
       const f=frames[idx];
       video.currentTime=(f.start_ms+f.end_ms)/2000;
     }
   }
   function hint(str){note.hidden=!str;note.textContent=str}
   function stopFilm(){
     auto=false;video.pause();cancelAnimationFrame(animation);
     btn.setAttribute('aria-label',t('Play recording','播放记录'));
     $('path',btn).setAttribute('d','M5 2L18 10L5 18Z');
   }
   function unavailable(){
     stopFilm();started=false;hint(t('Video unavailable · Use the chart','画面暂不可用 · 可查看曲线'));
   }
   // Make the complete short clip seekable even on hosts without HTTP byte ranges.
   async function loadFilm(){
     if(started)return;
     started=true;
     hint(t('Loading footage…','正在加载画面…'));
     const op=pending=new AbortController();
     try{
       const resp=await fetch('videos/'+curr+'-dev.mp4',{signal:op.signal});
       if(!resp.ok)throw Error('clip');
       const blob=await resp.blob();
       if(pending!==op)return;
       if(objectUrl)URL.revokeObjectURL(objectUrl);
       objectUrl=URL.createObjectURL(blob);
       video.preload='auto';video.src=objectUrl;video.load();
     }catch(e){if(pending===op)unavailable()}
   }
   function go(i){
     stopFilm();loadFilm();render(i,true);
     if(video.readyState<2&&!video.error)hint(t('Loading footage…','正在加载画面…'));
   }
   function change(world){
     stopFilm();pending?.abort();pending=null;started=false;curr=world;
     if(objectUrl)URL.revokeObjectURL(objectUrl);
     objectUrl=null;
     video.poster='videos/'+curr+'-start.png';
     video.removeAttribute('src');video.load();hint('');
     press(all('[data-pass-world]'),b=>b.dataset.passWorld===world);
     const c=clips.find(v=>v.world===world);
     frames=c.frames;slider.max=frames.length-1;radius=c.success_radius_m;
     const ids=frames.filter(f=>f.inside_R).map(f=>f.frame_idx);
     marks={enter:ids[0],exit:ids.at(-1)+1,closest:frames.reduce((x,y)=>x.distance_m<=y.distance_m?x:y).frame_idx};
     $('#pass-label').textContent=targets[world]+'  ·  R = '+radius+' m';
     const band=ids[0]+'–'+ids.at(-1);
     $('#pass-band').textContent=t('Frames '+band+' · '+ids.length+' in range','第 '+band+' 帧 · 共 '+ids.length+' 帧');
     plot();render(0,false);intro(graph);
   }
   function tickFilm(){
     if(video.paused)return;
     const i=frames.findIndex(f=>video.currentTime*1000<f.end_ms);
     if(i!==idx&&i>=0)render(i,false);
     animation=requestAnimationFrame(tickFilm);
   }
   video.addEventListener('loadedmetadata',()=>{
     if(!started)return;
     sync();
     if(auto)begin();
   });
   video.addEventListener('seeked',()=>hint(''));
   video.addEventListener('loadeddata',()=>{if(!video.seeking)hint('')});
   video.addEventListener('playing',()=>{hint('');cancelAnimationFrame(animation);tickFilm()});
   video.addEventListener('waiting',()=>hint(t('Loading footage…','正在加载画面…')));
   video.addEventListener('error',()=>{if(started)unavailable()});
   video.addEventListener('ended',()=>{stopFilm();render(frames.length-1,false)});
   function begin(){
     video.play().catch(err=>{if(err.name!=='AbortError')unavailable()});
   }
   btn.addEventListener('click',()=>{
     if(auto||!video.paused){stopFilm();return}
     if(idx===frames.length-1){render(0,false);if(video.readyState>0)video.currentTime=0}
     auto=true;loadFilm();
     btn.setAttribute('aria-label',t('Pause','暂停'));
     $('path',btn).setAttribute('d','M4 2H8V18H4ZM12 2H16V18H12Z');
     if(video.readyState>0)begin();
   });
   slider.addEventListener('input',()=>go(+slider.value));
   graph.addEventListener('click',e=>{const pt=new DOMPoint(e.clientX,e.clientY).matrixTransform(graph.getScreenCTM().inverse());go(Math.min(frames.length-1,Math.max(0,Math.round((pt.x-42)*(frames.length-1)/406))))});
   all('[data-pass-world]').forEach(b=>b.addEventListener('click',()=>change(b.dataset.passWorld)));
   all('[data-pass-mark]').forEach(b=>b.addEventListener('click',()=>go(marks[b.dataset.passMark])));
   document.addEventListener('visibilitychange',()=>{if(document.hidden)stopFilm()});
   if('IntersectionObserver' in window)new IntersectionObserver(es=>{if(!es[0].isIntersecting)stopFilm()}).observe(box);
   change('mars');
 }
 if(window.SPACE_VIDEO_CONTEXT?.clips)passExample();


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
