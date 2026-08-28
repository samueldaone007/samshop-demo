const SamsCart = (function () {
  const drawer = document.getElementById('drawer');
  const overlay = document.getElementById('overlay');
  const countEl = document.getElementById('cartCount');
  const totalEl = document.getElementById('drawerTotal');
  const itemsEl = document.getElementById('receiptItems');

  function open() {
    drawer.classList.add('open');
    overlay.classList.add('open');
  }

  function close() {
    drawer.classList.remove('open');
    overlay.classList.remove('open');
  }

  function refresh() {
    fetch('/cart/partial/', { headers: { 'X-Requested-With': 'XMLHttpRequest' } })
      .then(r => r.text())
      .then(html => { itemsEl.innerHTML = html; })
      .catch(() => {});

    fetch('/cart/', { headers: { 'X-Requested-With': 'XMLHttpRequest' } })
      .then(() => {}); // no-op placeholder; count/total refreshed via add response instead
  }

  function setBadge(count, total) {
    if (countEl) countEl.textContent = count;
    if (totalEl) totalEl.textContent = total;
  }

  // Intercept "remove" forms inside the drawer so it updates without a full page reload
  document.addEventListener('submit', function (e) {
    const form = e.target;
    if (form.matches('.drawer .inline-form') || form.closest('#receiptItems')) {
      e.preventDefault();
      fetch(form.action, {
        method: 'POST',
        headers: { 'X-Requested-With': 'XMLHttpRequest' },
        body: new FormData(form),
      })
        .then(r => r.json())
        .then(data => {
          if (data.ok) {
            setBadge(data.cart_count, data.cart_total);
            refresh();
          }
        });
    }
  });

  return { open, close, refresh, setBadge };
})();
