/* Offline API bridge for the Android build.
   On the desktop/Python server this file is a no-op: `GaussAndroid`
   only exists inside the APK WebView. */
(function () {
  'use strict';

  const bridge = window.GaussAndroid;
  if (!bridge || typeof bridge.request !== 'function') return;

  const nativeFetch = window.fetch.bind(window);

  function jsonResponse(payload, status) {
    return new Response(JSON.stringify(payload), {
      status,
      headers: { 'Content-Type': 'application/json; charset=utf-8' },
    });
  }

  window.fetch = async function offlineFetch(input, init) {
    const url = typeof input === 'string' ? input : input && input.url;
    if (!url || !url.startsWith('/api/')) {
      return nativeFetch(input, init);
    }

    const path = url.split('?')[0];
    let payload = {};
    if (init && typeof init.body === 'string') {
      try {
        payload = JSON.parse(init.body);
      } catch (error) {
        payload = {};
      }
    }

    try {
      const raw = bridge.request(path, JSON.stringify(payload));
      const reply = JSON.parse(raw);
      if (reply && reply.ok) return jsonResponse(reply.data, 200);
      return jsonResponse({ detail: (reply && reply.detail) || 'Ошибка движка.' }, 422);
    } catch (error) {
      return jsonResponse({ detail: error.message || 'Ошибка встроенного движка.' }, 500);
    }
  };
})();
