/* DMS Lang Switcher — shared across blog + insights pages */
(function () {
  'use strict';

  function init() {
    var switcher  = document.getElementById('langSwitcher');
    var btn       = document.getElementById('langBtn');
    var current   = document.getElementById('langCurrent');
    var menu      = document.getElementById('langMenu');
    if (!switcher || !btn || !menu) return;

    var LABELS = { en: 'EN', es: 'ES', fr: 'FR', it: 'IT', pt: 'PT' };

    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      switcher.classList.toggle('open');
    });

    document.addEventListener('click', function () {
      switcher.classList.remove('open');
    });

    menu.querySelectorAll('button').forEach(function (b) {
      b.addEventListener('click', function () {
        var lang = b.dataset.lang;
        if (current) current.textContent = LABELS[lang] || lang.toUpperCase();
        menu.querySelectorAll('button').forEach(function (x) { x.classList.remove('active'); });
        b.classList.add('active');
        switcher.classList.remove('open');

        if (lang !== 'en' && !document.getElementById('gt-script')) {
          var s = document.createElement('script');
          s.id  = 'gt-script';
          s.src = '//translate.google.com/translate_a/element.js?cb=googleTranslateInit';
          document.body.appendChild(s);
          window.googleTranslateInit = function () {
            new window.google.translate.TranslateElement(
              { pageLanguage: 'en', includedLanguages: 'es,fr,it,pt', autoDisplay: false },
              'gt-element'
            );
            setTimeout(function () {
              var sel = document.querySelector('.goog-te-combo');
              if (sel) { sel.value = lang; sel.dispatchEvent(new Event('change')); }
            }, 1200);
          };
        }
      });
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
}());
