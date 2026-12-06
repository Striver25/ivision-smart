// Google Analytics 4 with consent (Nigeria Data Protection Act 2023).
// Nothing is loaded and no cookies are set until the visitor clicks "Accept".
// The Measurement ID comes from <html data-ga="G-XXXXXXX">, set by website/build.py (GA_ID).
(function () {
  var id = document.documentElement.getAttribute('data-ga');
  if (!id) return;
  var KEY = 'ivs-analytics-consent';
  function getChoice() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function setChoice(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }

  var loaded = false;
  function load() {
    if (loaded) return; loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', id, { anonymize_ip: true });
    var s = document.createElement('script');
    s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(id);
    document.head.appendChild(s);
  }
  function track(name, params) { if (loaded && window.gtag) window.gtag('event', name, params || {}); }

  // Lead events: WhatsApp, phone, email, StaySuite demo, enquiry form
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var href = a.getAttribute('href') || '';
    var where = { link_text: (a.textContent || '').trim().slice(0, 60), page_path: location.pathname };
    if (href.indexOf('wa.me/') !== -1) {
      track(/staysuite/i.test(decodeURIComponent(href)) ? 'staysuite_demo_click' : 'whatsapp_click', where);
    } else if (href.indexOf('tel:') === 0) track('phone_click', where);
    else if (href.indexOf('mailto:') === 0) track('email_click', where);
  });
  var form = document.getElementById('enquiry');
  if (form) form.addEventListener('submit', function (e) {
    var via = (e.submitter && e.submitter.value) || 'whatsapp';
    var svc = (form.service && form.service.value) || 'not set';
    if (form.name.value && form.phone.value && form.message.value) track('generate_lead', { method: via, service: svc });
  });

  // Consent banner
  function banner() {
    var b = document.createElement('div');
    b.className = 'consent';
    b.setAttribute('role', 'region');
    b.setAttribute('aria-label', 'Cookie consent');
    b.innerHTML = '<p>We use Google Analytics cookies to understand how visitors use this site, so we can improve it. ' +
      'No data is collected unless you accept. <a href="/privacy/">Privacy notice</a></p>' +
      '<div class="consent-btns"><button type="button" class="btn btn-ghost" data-v="declined">Decline</button>' +
      '<button type="button" class="btn btn-primary" data-v="granted">Accept</button></div>';
    b.addEventListener('click', function (e) {
      var v = e.target.getAttribute && e.target.getAttribute('data-v');
      if (!v) return;
      setChoice(v); b.remove();
      if (v === 'granted') load();
    });
    document.body.appendChild(b);
  }

  var choice = getChoice();
  if (choice === 'granted') load();
  else if (choice !== 'declined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', banner); else banner();
  }
  // Footer link lets visitors change their mind
  document.addEventListener('click', function (e) {
    if (e.target.id === 'cookie-settings') { e.preventDefault(); try { localStorage.removeItem(KEY); } catch (x) {} location.reload(); }
  });
})();
