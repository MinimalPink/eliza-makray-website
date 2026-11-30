/* Calendário Musas page: video on tap, pre-sale loop video, sticky bar, pre-sale end date. */
(function () {
  var fig = document.querySelector('.cal-video'), v = fig.querySelector('video'), b = fig.querySelector('.cal-play');
  function play() { fig.classList.add('playing'); v.controls = true; v.muted = false; var p = v.play(); if (p && p.catch) p.catch(function () {}); }
  b.addEventListener('click', play);
  document.querySelectorAll('[data-play-video]').forEach(function (a) {
    a.addEventListener('click', function (e) { e.preventDefault(); fig.scrollIntoView({ behavior: 'smooth', block: 'center' }); play(); });
  });

  /* After the pre-sale ends: hide the pre-sale lines and the pre-sale video, and switch the buttons
     to their after-sale label and WhatsApp text (data-after-label / data-after-href). */
  var ended = Date.now() >= Date.parse(document.body.dataset.presaleEnds || '2026-12-07T00:00:00-03:00');
  if (ended) {
    document.querySelectorAll('[data-presale]').forEach(function (e) { e.hidden = true; });
    document.querySelectorAll('[data-after-label]').forEach(function (a) {
      var s = a.querySelector('span'); if (s) s.textContent = a.dataset.afterLabel;
      if (a.dataset.afterHref) a.href = a.dataset.afterHref;
    });
  }

  var pv = document.querySelector('.cal-final-media video');
  if (!ended && pv && 'IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) { if (!pv.getAttribute('src')) pv.src = pv.dataset.src; var q = pv.play(); if (q && q.catch) q.catch(function () {}); }
        else pv.pause();
      });
    }, { rootMargin: '200px 0px' }).observe(pv);
  }

  /* Sticky bar (phones): visible after the top buttons scrolled away, hidden from the closing section on. */
  var bar = document.querySelector('.cal-bar'), hero = document.querySelector('.cal-actions'), fin = document.querySelector('.cal-final');
  if (bar && 'IntersectionObserver' in window) {
    var vis = { h: true, f: false };
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.target === hero) vis.h = e.isIntersecting; /* also on the first screen when the main button is still below it */
        else vis.f = e.isIntersecting || e.boundingClientRect.top < 0;
      });
      var on = !vis.h && !vis.f;
      bar.classList.toggle('on', on);
      bar.inert = !on;
    });
    io.observe(hero); io.observe(fin);
    bar.inert = true;
  }
})();
