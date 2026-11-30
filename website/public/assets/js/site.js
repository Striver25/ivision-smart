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

  // Footer year
  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();

  // Enquiry form: sends a pre-filled message by WhatsApp (default) or email. No data is stored on this website.
  var form = document.getElementById('enquiry');
  if (form) {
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
        window.location.href = 'mailto:hamisubashiru@gmail.com?subject=' + encodeURIComponent('Website enquiry: ' + (service || 'General')) + '&body=' + encodeURIComponent(text);
      } else {
        window.open('https://wa.me/2348033885969?text=' + encodeURIComponent(text), '_blank', 'noopener');
      }
    });
  }
})();
