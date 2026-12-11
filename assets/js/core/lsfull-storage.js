// LSFULL only. Keep the logical keys inside projects and exported files unchanged.
(function (win) {
  'use strict';
  const prefix = 'lsfull:';
  // These keys already belonged exclusively to LSFULL before storage isolation.
  const licenses = new Set([
    'lsfull_logicsoft_device_id_v1', 'lsfull_logicsoft_full_v1',
    'lsfull_logicsoft_license_info_v1', 'lsfull_simuplc_billing_audit_v15',
    'lsfull_simuplc_play_entitlement_v2', 'lsfull_simuplc_play_entitlement_v3',
    'lsfull_simuplc_play_entitlements_v4', 'lsfull_simuplc_play_pending_v14',
    'lsfull_simuplc_play_pending_v15'
  ]);

  function physical(name) {
    const key = String(name);
    return licenses.has(key) ? key : prefix + key;
  }

  function logical(key) {
    if (licenses.has(key)) return key;
    if (!key || !key.startsWith(prefix)) return null;
    const name = key.slice(prefix.length);
    return physical(name) === key ? name : null;
  }

  function scoped(store) {
    function keys() {
      const result = [];
      for (let i = 0; i < store.length; i++) {
        const name = logical(store.key(i));
        if (name !== null) result.push(name);
      }
      return result;
    }
    return Object.freeze({
      getItem: key => store.getItem(physical(key)),
      setItem: (key, value) => store.setItem(physical(key), value),
      removeItem: key => store.removeItem(physical(key)),
      clear() { keys().forEach(key => store.removeItem(physical(key))); },
      key(index) { return keys()[index] ?? null; },
      get length() { return keys().length; }
    });
  }

  // Scope this document only, including older scripts still in the offline cache.
  // Never patch Storage.prototype or the parent window.
  for (const name of ['localStorage', 'sessionStorage']) {
    let value;
    try { value = scoped(win[name]); } catch (_) { value = undefined; }
    Object.defineProperty(win, name, { value, configurable: false, writable: false });
  }

  // Only forward this app's events. Never pass the native storageArea to modules.
  win.addEventListener('storage', event => {
    event.stopImmediatePropagation();
    const key = logical(event.key);
    if (key !== null) win.dispatchEvent(new CustomEvent('lsfull:storage', { detail: { key } }));
  }, true);
  Object.defineProperty(win, 'LSFULLStorageReady', { value: true });
})(window);
