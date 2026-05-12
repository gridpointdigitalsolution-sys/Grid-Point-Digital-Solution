(function () {
  if (!document.querySelector('link[href*="calendly.com/assets"]')) {
    var css = document.createElement('link');
    css.rel = 'stylesheet';
    css.href = 'https://assets.calendly.com/assets/external/widget.css';
    document.head.appendChild(css);
  }

  var widgetScriptLoaded = !!document.querySelector('script[src*="calendly.com/assets/external/widget.js"]');
  if (!widgetScriptLoaded) {
    var script = document.createElement('script');
    script.src = 'https://assets.calendly.com/assets/external/widget.js';
    script.async = true;
    document.body.appendChild(script);
  }

  document.addEventListener('click', function (e) {
    var link = e.target.closest('a[href*="calendly.com"]');
    if (!link) return;
    if (link.closest('.calendly-inline-widget')) return;
    e.preventDefault();
    var url = link.href;
    function open() { Calendly.initPopupWidget({ url: url }); }
    if (typeof Calendly !== 'undefined') {
      open();
    } else {
      var s = document.querySelector('script[src*="calendly.com/assets/external/widget.js"]');
      if (s) { s.addEventListener('load', open); }
      else { window.open(url, '_blank', 'noopener'); }
    }
  });
})();
