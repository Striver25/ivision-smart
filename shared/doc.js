// Adds the running header and footer to every <section class="page" data-sec="..."> in a print document.
// <body data-root="../" data-foot="Company profile 2026">
(function () {
  const b = document.body;
  const root = b.dataset.root || '../';
  const foot = b.dataset.foot || 'IVISION Smart Resources';
  document.querySelectorAll('section.page[data-sec]').forEach((p) => {
    const dark = p.classList.contains('dark');
    const logo = root + 'brand/logo/' + (dark ? 'ivision-logo-horizontal-reversed.svg' : 'ivision-logo-horizontal.svg');
    const head = document.createElement('div');
    head.className = 'run-head';
    head.innerHTML = '<img src="' + logo + '" alt=""><span class="sec"></span>';
    head.querySelector('.sec').textContent = p.dataset.sec;
    const f = document.createElement('div');
    f.className = 'run-foot';
    f.innerHTML = '<span></span><span class="pg"></span>';
    f.firstChild.textContent = 'IVISION SMART RESOURCES · ' + foot + ' · www.ivisionsmart.com.ng';
    p.prepend(head);
    p.append(f);
  });
})();
