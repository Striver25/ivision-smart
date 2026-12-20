// IVISION Smart Resources — small progressive enhancements. The site works without JavaScript.
(function () {
  // Mobile navigation
  var btn = document.querySelector('.menu-btn');
  var nav = document.getElementById('nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { nav.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); btn.focus(); }
    });
  }

  // Accessible tabs (StaySuite module explorer)
  var tabs = [].slice.call(document.querySelectorAll('[role="tab"]'));
  function show(t, focus) {
    tabs.forEach(function (x) { var on = x === t; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1;
      document.getElementById(x.getAttribute('aria-controls')).hidden = !on; });
    if (focus) t.focus();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { show(t); });
    t.addEventListener('keydown', function (e) {
      var k = e.key, n = null;
      if (k === 'ArrowDown' || k === 'ArrowRight') n = tabs[(i + 1) % tabs.length];
      if (k === 'ArrowUp' || k === 'ArrowLeft') n = tabs[(i - 1 + tabs.length) % tabs.length];
      if (n) { e.preventDefault(); show(n, true); }
    });
  });

  // Footer year
  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();

  // Enquiry form: sends a pre-filled message by WhatsApp (default) or email. No data is stored on this website.
  var form = document.getElementById('enquiry');
  if (form) {
    // Pre-select the service when linked as /contact/?service=staysuite
    var want = new URLSearchParams(location.search).get('service');
    if (want === 'staysuite' && form.service) form.service.value = 'iVision StaySuite (hotel software)';
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var d = new FormData(form);
      var name = (d.get('name') || '').toString().trim();
      var phone = (d.get('phone') || '').toString().trim();
      var service = (d.get('service') || '').toString();
      var location = (d.get('location') || '').toString().trim();
      var message = (d.get('message') || '').toString().trim();
      var errors = form.querySelector('.form-errors');
      if (!name || !phone || !message) {
        errors.textContent = 'Please enter your name, phone number and a short message.';
        errors.hidden = false;
        (name ? (phone ? form.message : form.phone) : form.name).focus();
        return;
      }
      errors.hidden = true;
      var text = 'Hello IVISION Smart Resources,\n\n' +
        'Name: ' + name + '\nPhone: ' + phone +
        (service ? '\nService: ' + service : '') +
        (location ? '\nLocation: ' + location : '') +
        '\n\n' + message;
      var via = (e.submitter && e.submitter.value) || 'whatsapp';
      if (via === 'email') {
        window.location.href = 'mailto:info@i-visionsmart.com?subject=' + encodeURIComponent('Website enquiry: ' + (service || 'General')) + '&body=' + encodeURIComponent(text);
      } else {
        window.open('https://wa.me/2348033885969?text=' + encodeURIComponent(text), '_blank', 'noopener');
      }
    });
  }
})();
