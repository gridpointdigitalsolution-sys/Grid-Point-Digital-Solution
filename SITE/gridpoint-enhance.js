(function(){
  // Scroll progress bar
  var bar = document.createElement('div');
  bar.className = 'gp-scroll-progress';
  document.documentElement.appendChild(bar);
  function onScroll(){
    var h = document.documentElement;
    var pct = (h.scrollTop) / (h.scrollHeight - h.clientHeight) * 100;
    bar.style.width = Math.max(0,Math.min(100,pct)) + '%';
  }
  document.addEventListener('scroll', onScroll, {passive:true});

  // Custom cursor (desktop hover)
  var canHover = window.matchMedia('(hover:hover) and (pointer:fine)').matches;
  if(canHover){
    var c = document.createElement('div');
    c.className = 'gp-cursor';
    document.body.appendChild(c);
    document.addEventListener('mousemove', function(e){
      c.style.transform = 'translate(' + e.clientX + 'px,' + e.clientY + 'px) translate(-50%,-50%)';
    }, {passive:true});
    document.addEventListener('mouseover', function(e){
      if(e.target.closest('a,button,input,textarea,select,[role="button"]')) c.classList.add('gp-hover');
      else c.classList.remove('gp-hover');
    });
  }

  // Hero spotlight follows mouse
  var hero = document.getElementById('hero');
  var spot = hero && hero.querySelector('.hero-spotlight');
  if(spot){
    hero.addEventListener('mousemove', function(e){
      var r = hero.getBoundingClientRect();
      spot.style.setProperty('--mx', ((e.clientX - r.left) / r.width * 100) + '%');
      spot.style.setProperty('--my', ((e.clientY - r.top) / r.height * 100) + '%');
    }, {passive:true});
  }

  // Scroll-reveal
  var sels = ['section > .container > *','.hero-tilt-inner > *','[class*="card"]','h2','h3'];
  var targets = [];
  sels.forEach(function(s){
    document.querySelectorAll(s).forEach(function(el){
      if(el.closest('#hero')) return;
      el.classList.add('gp-reveal');
      targets.push(el);
    });
  });
  if('IntersectionObserver' in window){
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(e){
        if(e.isIntersecting){ e.target.classList.add('gp-in'); io.unobserve(e.target); }
      });
    },{threshold:0.12, rootMargin:'0px 0px -60px 0px'});
    targets.forEach(function(t){ io.observe(t); });
  } else { targets.forEach(function(t){ t.classList.add('gp-in'); }); }

  // Lazy-load below-the-fold images
  document.querySelectorAll('img').forEach(function(img,i){
    if(!img.hasAttribute('loading') && i>2){ img.setAttribute('loading','lazy'); img.setAttribute('decoding','async'); }
  });
  document.querySelectorAll('iframe').forEach(function(f){
    if(!f.hasAttribute('loading')) f.setAttribute('loading','lazy');
  });

  // Letter-by-letter reveal on h2 (editorial flourish)
  document.querySelectorAll('h2').forEach(function(h){
    if(h.dataset.gpSplit) return;
    h.dataset.gpSplit = '1';
    var txt = h.textContent;
    h.textContent = '';
    txt.split('').forEach(function(ch,i){
      var s = document.createElement('span');
      s.textContent = ch;
      s.style.display = 'inline-block';
      s.style.opacity = '0';
      s.style.transform = 'translateY(.4em)';
      s.style.transition = 'opacity .6s ease, transform .6s ease';
      s.style.transitionDelay = (i * 18) + 'ms';
      h.appendChild(s);
    });
    if('IntersectionObserver' in window){
      var io2 = new IntersectionObserver(function(es){
        es.forEach(function(e){
          if(e.isIntersecting){
            Array.from(e.target.children).forEach(function(s){ s.style.opacity='1'; s.style.transform='none'; });
            io2.unobserve(e.target);
          }
        });
      },{threshold:.2});
      io2.observe(h);
    } else {
      Array.from(h.children).forEach(function(s){ s.style.opacity='1'; s.style.transform='none'; });
    }
  });
})();
