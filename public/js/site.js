/* gemtour.lk — small progressive enhancements. No framework, no dependencies. */
(function () {
  'use strict';

  /* ---- mobile menu ---- */
  var nav = document.getElementById('nav'),
      burger = document.getElementById('menuBtn');
  if (nav && burger) {
    burger.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.querySelectorAll('.nav-links a').forEach(function (a) {
      a.addEventListener('click', function () {
        nav.classList.remove('open');
        burger.setAttribute('aria-expanded', 'false');
      });
    });
  }

  /* ---- clear the blurred placeholder once the real photo is in ---- */
  function settle(img) { img.style.backgroundImage = 'none'; }
  document.querySelectorAll('.ph img').forEach(function (img) {
    if (img.complete && img.naturalWidth) settle(img);
    else img.addEventListener('load', function () { settle(img); }, { once: true });
  });

  /* ---- gallery lightbox (built on first click so it adds nothing to page weight) ---- */
  var shots = document.querySelectorAll('[data-lb]');
  if (shots.length) {
    var dlg = null;
    var ensure = function () {
      if (dlg) return dlg;
      dlg = document.createElement('dialog');
      dlg.className = 'lb';
      dlg.innerHTML = '<button class="dlg-x lb__x" type="button" aria-label="Close">&times;</button>' +
                      '<figure class="polaroid tape"></figure>';
      dlg.addEventListener('click', function (e) {
        if (e.target === dlg || e.target.classList.contains('lb__x')) dlg.close();
      });
      document.body.appendChild(dlg);
      return dlg;
    };
    shots.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var inner = btn.querySelector('img');
        if (!inner || (!inner.currentSrc && !inner.src)) return;
        var d = ensure(), fig = d.querySelector('figure');
        var img = document.createElement('img');
        img.src = btn.getAttribute('data-full') || inner.currentSrc || inner.src;
        img.alt = inner.alt;
        var cap = document.createElement('figcaption');
        cap.textContent = btn.getAttribute('data-cap') || inner.alt;
        fig.replaceChildren(img, cap);
        if (typeof d.showModal === 'function') d.showModal();
      });
    });
  }

  /* ---- quote builder ---- */
  var form = document.getElementById('planner');
  if (!form) return;

  var WA = document.body.getAttribute('data-wa') || '94768901423';
  var dateEl = document.getElementById('f-date');
  var pad = function (n) { return String(n).padStart(2, '0'); };
  var ymd = function (d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); };
  var today = new Date(), tmr = new Date();
  tmr.setDate(today.getDate() + 1);
  if (dateEl) { dateEl.min = ymd(today); dateEl.value = ymd(tmr); }

  function prettyDate(v) {
    if (!v) return 'Flexible';
    var d = new Date(v + 'T12:00:00');
    if (isNaN(d)) return 'Flexible';
    return d.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' });
  }
  function picked(name) {
    var el = form.querySelector('input[name="' + name + '"]:checked');
    return el || null;
  }
  function v(id) { var e = document.getElementById(id); return e ? e.value.trim() : ''; }
  function set(id, txt) { var e = document.getElementById(id); if (e) e.textContent = txt; }

  function update() {
    var tourEl = picked('tour'), guestEl = picked('guests');
    if (!tourEl) return;
    var tourName = tourEl.getAttribute('data-name'),
        shortName = tourEl.parentNode.querySelector('span').childNodes[0].nodeValue.trim(),
        price = tourEl.getAttribute('data-price'),
        guests = guestEl ? guestEl.value : '2',
        big = guests === '4+',
        pickup = v('f-pickup') || 'Ratnapura city',
        date = dateEl ? dateEl.value : '',
        name = v('f-name'), hotel = v('f-hotel'), note = v('f-note');

    set('t-tour', shortName);
    set('t-date', prettyDate(date));
    set('t-guests', big ? '4 or more' : guests);
    set('t-pickup', pickup);

    var total = document.getElementById('t-total');
    if (total) total.innerHTML = big ? 'Ask' : '<sup>$</sup>' + price;

    var note2 = 'Flat rate for the whole group, up to 3 guests.';
    if (big) note2 = 'Larger groups need a second car — Harindu will send you a price.';
    if (pickup !== 'Ratnapura city') note2 += ' Pickup from ' + pickup + ' adds a driver’s fee, which he will confirm.';
    set('t-note', note2);

    var lines = [
      'Hi Harindu! I would like to book a tour with Summer Ridge Travels.',
      '',
      'Tour: ' + tourName,
      'Date: ' + prettyDate(date),
      'Guests: ' + (big ? '4 or more' : guests),
      'Pickup: ' + pickup + (hotel ? ' (' + hotel + ')' : '')
    ];
    if (name) lines.push('Name: ' + name);
    if (note) lines.push('Note: ' + note);
    lines.push('');
    lines.push(big
      ? 'Could you send me a price for our group?'
      : 'Quoted total: $' + price + ' USD' + (pickup !== 'Ratnapura city' ? ' plus pickup fee' : ''));
    lines.push('Please let me know if the date is free. Thank you!');

    var btn = document.getElementById('t-send');
    if (btn) btn.href = 'https://wa.me/' + WA + '?text=' + encodeURIComponent(lines.join('\n'));
  }

  form.addEventListener('input', update);
  form.addEventListener('change', update);
  update();
})();
