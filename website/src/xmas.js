(function(){
  var d=document, root=d.documentElement, reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ── from 27 December until the everyday site goes back up, the wording moves on to New Year ── */
  var nowD=new Date(), mo=nowD.getUTCMonth();
  if((mo===11&&nowD.getUTCDate()>=27)||mo===0) [].forEach.call(d.querySelectorAll('[data-ny]'),function(el){el.innerHTML=el.getAttribute('data-ny')});

  /* ── grand entrance: plays once per visit, any tap, key or scroll skips it ── */
  var intro=d.getElementById('intro');
  if(intro){
    if(!root.classList.contains('show-intro')){ intro.remove(); }
    else{
      try{sessionStorage.setItem('ba-intro','1')}catch(e){}
      var done=false;
      function finish(){ if(done) return; done=true; root.classList.remove('show-intro'); intro.remove(); }
      function skip(){ if(done||intro.classList.contains('go')) return; intro.classList.add('go'); setTimeout(finish,850); }
      intro.addEventListener('click',skip);
      addEventListener('keydown',skip,{once:true});
      addEventListener('wheel',skip,{once:true,passive:true});
      addEventListener('touchmove',skip,{once:true,passive:true});
      setTimeout(finish,3250);
    }
  }

  /* ── countdown: to Christmas Day, then to the New Year (UK is on GMT all December) ── */
  var cd=d.getElementById('countdown');
  if(cd){
    var u={}; ['d','h','m','s'].forEach(function(k){u[k]=cd.querySelector('[data-u="'+k+'"]')});
    var lab=cd.querySelector('.cd-l'), msg=cd.querySelector('.cd-msg');
    function pad(n){return (n<10?'0':'')+n}
    function tick(){
      var now=new Date(), y=now.getUTCFullYear(), t=now.getTime(), target, label, text;
      if(now.getUTCMonth()===0){ text='Happy New Year'; }
      else if(t<Date.UTC(y,11,25)){ target=Date.UTC(y,11,25); label='until Christmas Day'; }
      else if(t<Date.UTC(y,11,26)){ text='Merry Christmas'; }
      else { target=Date.UTC(y+1,0,1); label='until the New Year'; }
      if(text){ cd.setAttribute('data-mode','msg'); msg.textContent=text==='Happy New Year'?'':text; return; }
      cd.removeAttribute('data-mode');
      var s=Math.max(0,Math.floor((target-t)/1000));
      u.d.textContent=Math.floor(s/86400); u.h.textContent=pad(Math.floor(s%86400/3600)); u.m.textContent=pad(Math.floor(s%3600/60)); u.s.textContent=pad(s%60);
      lab.textContent=label;
    }
    tick(); setInterval(tick,1000);
  }

  /* ── snowfall with the odd golden glint; pauses when the tab is hidden, can be switched off ── */
  var c=d.getElementById('snow'), btn=d.getElementById('snowToggle');
  if(!c||reduce){ if(btn) btn.hidden=true; if(c) c.remove(); return; }
  var x=c.getContext('2d'), W, H, flakes=[], on=true, raf=0, dpr=Math.min(devicePixelRatio||1,2);
  try{ if(localStorage.getItem('ba-snow')==='off') on=false }catch(e){}
  function size(){W=innerWidth;H=innerHeight;c.width=W*dpr;c.height=H*dpr;c.style.width=W+'px';c.style.height=H+'px';x.setTransform(dpr,0,0,dpr,0,0)}
  function make(top){var g=Math.random()<.12;return {x:Math.random()*W,y:top?-10:Math.random()*H,r:g?2.2+Math.random()*2:1+Math.random()*2.6,v:.3+Math.random()*.85,s:Math.random()*6.28,w:.3+Math.random()*.8,a:.35+Math.random()*.55,g:g}}
  function fill(){var n=Math.round(Math.min(95,Math.max(30,W/15)));flakes=[];for(var i=0;i<n;i++)flakes.push(make(false))}
  function spark(f){var r=f.r*1.6, tw=.35+.65*Math.abs(Math.sin(f.s*3));x.globalAlpha=f.a*tw;x.fillStyle='#ffd978';
    x.beginPath();x.moveTo(f.x,f.y-r);x.quadraticCurveTo(f.x,f.y,f.x+r,f.y);x.quadraticCurveTo(f.x,f.y,f.x,f.y+r);x.quadraticCurveTo(f.x,f.y,f.x-r,f.y);x.quadraticCurveTo(f.x,f.y,f.x,f.y-r);x.fill()}
  function tick2(){
    x.clearRect(0,0,W,H);
    for(var i=0;i<flakes.length;i++){var f=flakes[i];f.y+=f.v;f.s+=.012;f.x+=Math.sin(f.s)*f.w*.5;
      if(f.y>H+6){flakes[i]=make(true);continue}
      if(f.g){spark(f);continue}
      x.globalAlpha=f.a;x.beginPath();x.arc(f.x,f.y,f.r,0,6.283);x.fillStyle='#fff';x.fill()}
    raf=requestAnimationFrame(tick2);
  }
  function start(){if(!raf&&on&&!d.hidden){raf=requestAnimationFrame(tick2)}}
  function stop(){cancelAnimationFrame(raf);raf=0;x.clearRect(0,0,W,H)}
  function label(){if(btn)btn.textContent=on?'❄ Snow: on':'❄ Snow: off'}
  size();fill();label();start();
  addEventListener('resize',function(){size();fill()});
  d.addEventListener('visibilitychange',function(){d.hidden?stop():start()});
  if(btn)btn.addEventListener('click',function(){on=!on;try{localStorage.setItem('ba-snow',on?'on':'off')}catch(e){}label();on?start():stop()});
})();
