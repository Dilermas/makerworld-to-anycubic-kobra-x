(() => {
  'use strict';
  const PT = /^pt/i.test(navigator.language || '');
  const select = document.getElementById('printerModel');
  const saved = document.getElementById('saved');
  if (!PT) {
    document.documentElement.lang = 'en';
    document.getElementById('lblModel').textContent = 'My printer';
    document.getElementById('more').textContent = 'More options';
  }
  document.getElementById('brand').textContent = KX_BRAND.vendor;
  select.replaceChildren(...KX_BRAND.models.map((m) => {
    const o = document.createElement('option');
    o.value = m.id;
    o.textContent = `${m.label} (${m.bed})`;
    return o;
  }));
  chrome.storage.sync.get({ printerModel: KX_BRAND.defaultModel }, (r) => {
    select.value = kxBrandModel(r.printerModel).id;
  });
  select.addEventListener('change', () => {
    chrome.storage.sync.set({ printerModel: select.value }, () => {
      saved.textContent = PT ? 'Salvo.' : 'Saved.';
    });
  });
  document.getElementById('more').addEventListener('click', () => {
    chrome.runtime.openOptionsPage();
  });
})();
