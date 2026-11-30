/* Calendário Musas page: video on tap, pre-sale loop video, sticky bar, pre-sale end date. */
(function(){
  var fig=document.querySelector('.cal-video'), v=fig.querySelector('video'), b=fig.querySelector('.cal-play');
  function play(){ fig.classList.add('playing'); v.controls=true; v.muted=false; var p=v.play(); if(p&&p.catch)p.catch(function(){}); }
  b.addEventListener('click',play);
  document.querySelectorAll('[data-play-video]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();fig.scrollIntoView({behavior:'smooth',block:'center'});play();});});
  if (Date.now() >= Date.parse(document.body.dataset.presaleEnds || '2026-12-07T00:00:00-03:00')) document.querySelectorAll('[data-presale]').forEach(function(e){e.hidden=true;});
  var pv=document.querySelector('.cal-final-media video');
  if(pv && 'IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches){
    new IntersectionObserver(function(es){es.forEach(function(e){ if(e.isIntersecting){ if(!pv.getAttribute('src')) pv.src=pv.dataset.src; var q=pv.play(); if(q&&q.catch)q.catch(function(){}); } else pv.pause(); });},{rootMargin:'200px 0px'}).observe(pv);
  }
  var bar=document.querySelector('.cal-bar'), hero=document.querySelector('.cal-actions'), fin=document.querySelector('.cal-final');
  if('IntersectionObserver' in window){ var vis={h:true,f:false};
    var io=new IntersectionObserver(function(es){es.forEach(function(e){ if(e.target===hero)vis.h=e.isIntersecting||e.boundingClientRect.top>0; else vis.f=e.isIntersecting; }); bar.classList.toggle('on',!vis.h&&!vis.f);});
    io.observe(hero); io.observe(fin); }
})();
