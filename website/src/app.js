(function(){
  var d=document, body=d.body, $=function(s,c){return (c||d).querySelector(s)}, $$=function(s,c){return [].slice.call((c||d).querySelectorAll(s))};
  var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ── header: solid on scroll, hide on scroll down, show on scroll up ── */
  var lastY=scrollY, ticking=false;
  function onScroll(){
    var y=scrollY;
    body.classList.toggle('scrolled',y>60);
    if(!body.classList.contains('menu-open')){
      if(y>220&&y>lastY+6) body.classList.add('head-hidden');
      else if(y<lastY-6||y<140) body.classList.remove('head-hidden');
    }
    lastY=y; ticking=false;
  }
  addEventListener('scroll',function(){if(!ticking){requestAnimationFrame(onScroll);ticking=true}},{passive:true});
  onScroll();

  /* ── mobile drawer ── */
  var burger=$('.burger');
  function setMenu(open){body.classList.toggle('menu-open',open);burger.setAttribute('aria-expanded',open);if(open)body.classList.remove('head-hidden')}
  burger.addEventListener('click',function(){setMenu(!body.classList.contains('menu-open'))});
  $$('.drawer a').forEach(function(a){a.addEventListener('click',function(){setMenu(false)})});
  addEventListener('keydown',function(e){if(e.key==='Escape'){setMenu(false);closeLb()}});

  /* ── reveal on scroll ── */
  if('IntersectionObserver' in window&&!reduce){
    var ro=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');ro.unobserve(e.target)}})},{threshold:.12,rootMargin:'0px 0px -6% 0px'});
    $$('.rv').forEach(function(el){ro.observe(el)});
  } else { $$('.rv').forEach(function(el){el.classList.add('in')}); }

  /* ── hero slideshow ── */
  var slides=$$('.hero-slide'), dots=$$('.hero-dots i'), si=0;
  function show(i){slides.forEach(function(s,k){
      if(k===i&&!s.style.backgroundImage) s.style.backgroundImage='url('+s.dataset.bg+')';
      s.classList.toggle('on',k===i)});
    dots.forEach(function(x,k){x.classList.toggle('on',k===i)})}
  if(slides.length>1&&!reduce){
    // preload the next image just before it is needed
    setInterval(function(){si=(si+1)%slides.length;var img=new Image();img.onload=function(){show(si)};img.onerror=function(){show(si)};img.src=slides[si].dataset.bg},7000);
  }

  /* ── videos: nothing downloads until the tile is on screen ── */
  function arm(v){ if(v.dataset.src&&!v.src){ v.src=v.dataset.src; v.load(); } }
  var vids=$$('video[data-src]');
  var quiet=reduce||(navigator.connection&&navigator.connection.saveData); // covers only, no autoplay
  if(quiet){} else if('IntersectionObserver' in window){
    var vo=new IntersectionObserver(function(es){es.forEach(function(e){var v=e.target;
      if(e.isIntersecting){arm(v);var p=v.play();if(p&&p.catch)p.catch(function(){})}
      else if(v.src){v.pause()}
    })},{threshold:.25});
    vids.forEach(function(v){vo.observe(v)});
  } else { vids.forEach(function(v){arm(v);v.play&&v.play()}); }
  // clips that should start a little way in
  $$('video[data-start]').forEach(function(v){var t=parseFloat(v.dataset.start);
    v.addEventListener('loadedmetadata',function(){try{v.currentTime=t}catch(e){}});
    v.addEventListener('timeupdate',function(){if(v.duration&&v.currentTime>=v.duration-.15){try{v.currentTime=t}catch(e){}}});
  });
  // playlists: each of these plays its clips one after another
  $$('video[data-list]').forEach(function(v){var list=v.dataset.list.split(','), i=0;
    v.addEventListener('ended',function(){v.style.opacity='0';setTimeout(function(){i=(i+1)%list.length;v.src=list[i];var p=v.play();if(p&&p.catch)p.catch(function(){});v.style.opacity=''},450)});
  });

  /* ── menu tabs ── */
  var tabs=$$('.tab'), panels=$$('.panel');
  function openMenu(id,scroll){
    clearFind();
    var hit=false;
    tabs.forEach(function(t){var on=t.dataset.tab===id;t.setAttribute('aria-selected',on);t.tabIndex=on?0:-1;if(on){hit=true;t.scrollIntoView({block:'nearest',inline:'center',behavior:reduce?'auto':'smooth'})}});
    if(!hit) return;
    panels.forEach(function(p){p.classList.toggle('on',p.id==='m-'+id)});
    if(scroll){var m=$('#menu');m&&m.scrollIntoView({behavior:reduce?'auto':'smooth'})}
  }
  window.openMenu=openMenu;

  /* ── menu search: looks at dish names and descriptions across every section ── */
  var menuEl=$('#menu'), find=$('#find'), findX=$('#findX'), findN=$('#findN');
  function norm(t){return t.toLowerCase().replace(/[^a-z0-9 ]+/g,' ').replace(/\bchill?y\b|\bchilies\b|\bchil+i(es)?\b/g,'chilli').replace(/\bda+l\b/g,'dal').replace(/\bpan+[ei]+r\b/g,'paneer').replace(/\bbir[iy]+[ay]*ni\b/g,'biryani').replace(/\bnan\b/g,'naan').replace(/\bkabab/g,'kebab').replace(/\bpop+[ao]d+[ou]m|\bpap+ad[aou]m/g,'papadom').replace(/\bsheekh|\bsheek\b/g,'seekh').replace(/\s+/g,' ').trim()}
  var rows=$$('.item,.main-row,.grill',menuEl).map(function(el){var n=$('.item-name,h4',el), ds=$('p',el), pid=el.closest('.panel').id;
    var name=n.firstChild.textContent;
    return {el:el,t:' '+norm(name+' '+(ds?ds.textContent:'')+' '+(el.dataset.s||'')+(pid==='m-veg'||pid==='m-vegstarters'?' veg vegetarian':'')+(pid==='m-grills'?' grills sizzler':''))}});
  function clearFind(){if(!menuEl.classList.contains('finding')&&!find.value)return;find.value='';runFind()}
  function runFind(){
    var q=norm(find.value), words=q?q.split(' '):[], on=q.length>1, n=0;
    menuEl.classList.toggle('finding',on); findX.hidden=!find.value;
    rows.forEach(function(r){var hit=on&&words.every(function(w){return r.t.indexOf(' '+w)>-1});r.el.classList.toggle('hit',hit);if(hit)n++});
    $$('.panel,.split > div',menuEl).forEach(function(b){b.classList.toggle('has',!!$('.hit',b))});
    findN.textContent=!on?'':n?n+(n===1?' dish':' dishes')+' found':'Nothing on the menu matches that. Give us a call, our chefs love a special request.';
  }
  find.addEventListener('input',runFind);
  find.addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();find.blur()}});
  findX.addEventListener('click',function(){clearFind();find.focus()});
  tabs.forEach(function(t,i){
    t.addEventListener('click',function(){openMenu(t.dataset.tab);
      var w=$('.tabs-wrap'), top=w.getBoundingClientRect().top; if(top<0||top>innerHeight*.6) w.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'})});
    t.addEventListener('keydown',function(e){var k=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;if(k){var n=tabs[(i+k+tabs.length)%tabs.length];n.focus();openMenu(n.dataset.tab)}});
  });
  $$('[data-open]').forEach(function(b){b.addEventListener('click',function(){openMenu(b.dataset.open,true)})});

  /* ── gallery filter + lightbox ── */
  var tiles=$$('.tile'), filters=$$('.filter');
  function filter(cat){
    filters.forEach(function(f){f.setAttribute('aria-pressed',f.dataset.cat===cat)});
    tiles.forEach(function(t){var on=cat==='all'?t.dataset.feat==='1':t.dataset.cat===cat;t.hidden=!on;
      var v=$('video',t); if(v&&!on&&v.src) v.pause();});
  }
  filters.forEach(function(f){f.addEventListener('click',function(){filter(f.dataset.cat)})});
  filter('all');

  var lb=$('#lb'), lbImg=$('#lbImg'), set=[], li=0;
  var lbFrom=null;
  function openLb(list,i){lbFrom=d.activeElement;set=list;li=i;lbImg.src=set[li].src;lbImg.alt=set[li].alt||'';lb.classList.add('on');body.style.overflow='hidden';$('.lb .x').focus()}
  function closeLb(){if(lb.classList.contains('on')){lb.classList.remove('on');body.style.overflow='';lbFrom&&lbFrom.focus({preventScroll:true})}}
  function nav(n){li=(li+n+set.length)%set.length;lbImg.src=set[li].src;lbImg.alt=set[li].alt||''}
  $$('[data-lb]').forEach(function(el){el.addEventListener('click',function(){
    var group=$$('[data-lb="'+el.dataset.lb+'"]').filter(function(x){return !x.hidden&&!(x.closest('.tile')&&x.closest('.tile').hidden)});
    var imgs=group.map(function(g){return $('img',g)});
    openLb(imgs,Math.max(0,group.indexOf(el)))})});
  lb.addEventListener('click',function(e){if(e.target===lb)closeLb()});
  // swipe between photos on a phone, and keep keyboard focus inside the viewer
  var sx=0; lb.addEventListener('touchstart',function(e){sx=e.touches[0].clientX},{passive:true});
  lb.addEventListener('touchend',function(e){var dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>45)nav(dx<0?1:-1)});
  lb.addEventListener('keydown',function(e){if(e.key!=='Tab')return;var b=$$('button',lb),i=b.indexOf(d.activeElement);e.preventDefault();b[(i+(e.shiftKey?-1:1)+b.length)%b.length].focus()});
  $('.lb .x').addEventListener('click',closeLb);
  $('.lb .p').addEventListener('click',function(){nav(-1)});
  $('.lb .n').addEventListener('click',function(){nav(1)});
  addEventListener('keydown',function(e){if(!lb.classList.contains('on'))return;if(e.key==='ArrowLeft')nav(-1);if(e.key==='ArrowRight')nav(1)});

  /* ── opening status (UK time) ── */
  var HOURS=/*HOURS*/{}, SPECIAL=/*SPECIAL*/{};
  function ukNow(){
    var p={};new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/London',weekday:'short',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hour12:false}).formatToParts(new Date()).forEach(function(x){p[x.type]=x.value});
    return {dow:['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].indexOf(p.weekday),key:p.year+'-'+p.month+'-'+p.day,mins:(+p.hour%24)*60+ +p.minute,y:+p.year,m:+p.month,d:+p.day};
  }
  function fmt(m){var h=Math.floor(m/60),mm=m%60,ap=h>=12?'pm':'am';h=h%12||12;return h+(mm?':'+(mm<10?'0':'')+mm:'')+ap}
  function dayInfo(dow,key){var s=SPECIAL[key];if(s)return s;var h=HOURS[dow];return {o:h[0],c:h[1]}}
  function nextKey(n){var t=new Date(Date.UTC(n.y,n.m-1,n.d+1));return {y:t.getUTCFullYear(),m:t.getUTCMonth()+1,d:t.getUTCDate(),dow:t.getUTCDay(),key:t.getUTCFullYear()+'-'+('0'+(t.getUTCMonth()+1)).slice(-2)+'-'+('0'+t.getUTCDate()).slice(-2)}}
  try{
    var n=ukNow(), t=dayInfo(n.dow,n.key), nx=nextKey(n), ni=dayInfo(nx.dow,nx.key), txt, open=false, label='Open today';
    function span(x){return x.c?fmt(x.o)+' – '+fmt(x.c):'from '+fmt(x.o)}
    var today=span(t)+(t.note?' ('+t.note+')':'');
    if(n.mins<t.o) txt='Opens today at '+fmt(t.o)+(t.note?' · '+t.note:'');
    // days given as "open from" have no confirmed closing time, so never claim "open now" on them
    else if(!t.c) txt='Open today from '+fmt(t.o)+(t.note?' · '+t.note:'');
    else if(n.mins<t.c){open=true;label='Open now';txt='Open now · until '+fmt(t.c)+(t.note?' · '+t.note:'')}
    else {label='Closed now, open tomorrow';today=span(ni)+(ni.note?' ('+ni.note+')':'');txt='Closed now · opens tomorrow at '+fmt(ni.o)}
    $$('[data-status]').forEach(function(el){el.textContent=txt});
    $$('.dot').forEach(function(el){el.classList.toggle('open',open)});
    $$('[data-today]').forEach(function(el){el.textContent=today});
    $$('[data-oplabel]').forEach(function(el){el.textContent=label;el.classList.toggle('open',open)});
    var row=$('.hours [data-dow="'+n.dow+'"]'); if(row) row.classList.add('today');
    // the weekly table shows the real hours for the coming seven days, festive days included
    var day=n, fest=false;
    for(var i=0;i<7;i++){var sp=SPECIAL[day.key], r=$('.hours [data-dow="'+day.dow+'"]');
      if(sp&&r){fest=true;r.lastElementChild.textContent=span(sp).replace(/^f/,'F')+(sp.note?' ('+sp.note+')':'')}
      day=i?nextKey(day):nx; }
    var hn=$('[data-hoursnote]'); if(hn&&fest) hn.hidden=false;
    $$('.fh[data-date]').forEach(function(el){el.classList.toggle('past',el.dataset.date<n.key);el.classList.toggle('now',el.dataset.date===n.key)});
  }catch(e){}

  /* ── active nav link ── */
  if('IntersectionObserver' in window){
    var links={};$$('.nav-links a[href^="#"]').forEach(function(a){links[a.getAttribute('href').slice(1)]=a});
    var so=new IntersectionObserver(function(es){es.forEach(function(e){var a=links[e.target.id];if(a&&e.isIntersecting){Object.keys(links).forEach(function(k){links[k].classList.remove('active')});a.classList.add('active')}})},{rootMargin:'-45% 0px -50% 0px'});
    Object.keys(links).forEach(function(id){var s=d.getElementById(id);s&&so.observe(s)});
  }

  /* ── load the map only when it is near the screen ── */
  var map=$('.map iframe[data-src]');
  if(map){ if('IntersectionObserver' in window){var mo=new IntersectionObserver(function(es){if(es[0].isIntersecting){map.src=map.dataset.src;mo.disconnect()}},{rootMargin:'400px'});mo.observe(map)} else map.src=map.dataset.src }

  var yr=$('#yr'); if(yr) yr.textContent=new Date().getFullYear();
})();
