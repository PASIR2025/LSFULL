/* SimuPLC LSFULL HMI 4.6.7 · Procesos industriales. */
const CACHE_NAME = 'lsfull-storage-v1';
const EDITOR_SHELL = [
  './assets/js/hmi-liquid-v467.js','./assets/js/hmi-gear-v467.js',
  './assets/js/hmi-motor-v462.js',
  './assets/css/hmi-conveyor-v460.css',
  './assets/js/hmi-processes-v435.js',
  './assets/js/hmi-network-v440.js','./assets/js/hmi-valve-v440.js','./assets/js/hmi-pump-v450.js',
  './assets/css/hmi-design.css?v=432','./assets/js/hmi-design.js?v=412b',
  './assets/js/fbd/fbd-wiring-service.js','./assets/js/fbd/fbd-simulation-view.js',
  './assets/js/fbd/fbd-labels.js','./assets/js/fbd/fbd-groups.js',
  './assets/css/edit-tools.css','./assets/js/shared/edit-history.js',
  './','./index.html','./control.html','./ladder_mobile_compact.html',
  './control.html?v=25.12-project-stability','./ladder_mobile_compact.html?v=25.2',
  './assets/js/fbd/fbd-movement-service.js',
  './assets/js/shared/branch-routes.js','./assets/js/fbd/fbd-segments.js',
  './assets/js/core/lsfull-storage.js','./assets/js/core/editor-themes.js','./assets/css/editor-themes.css'
];
const APP_SHELL = [
  "./.nojekyll",
  "./HMI_ANALOGICO_PRUEBA.png",
  "./HMI_ANALOGICO_PRUEBA_MOVIL.png",
  "./VERSION.json",
  "./arduino512.jpg",
  "./assets/css/app.css",
  "./assets/js/billing-config.js",
  "./assets/js/codegen/esp32-codegen.js",
  "./assets/js/codegen/mcu-codegen-controller.js",
  "./assets/js/codegen/variable-manager.js",
  "./assets/js/control/control-editor.js",
  "./assets/js/control/control-host.js",
  "./assets/js/core/action-controller.js",
  "./assets/js/core/app-config.js",
  "./assets/js/core/editor-frame-bridge.js",
  "./assets/js/core/editor-service.js",
  "./assets/js/core/ladder-foundation.js",
  "./assets/js/core/ladder-host-bridge.js",
  "./assets/js/core/ladder-recovery-bridge.js",
  "./assets/js/core/pdf-composer-v25.js",
  "./assets/js/core/phase1-bootstrap.js",
  "./assets/js/core/plc-profile-ui.js",
  "./assets/js/core/plc-profile.js",
  "./assets/js/core/project-io.js",
  "./assets/js/core/project-repository.js",
  "./assets/js/core/project-schema.js",
  "./assets/js/core/recovery-manager.js",
  "./assets/js/core/storage-safe.js",
  "./assets/js/core/unified-project-manager-v19.js",
  "./assets/js/fbd/fbd-analog-service.js",
  "./assets/js/fbd/fbd-component-service.js",
  "./assets/js/fbd/fbd-documentation-service.js",
  "./assets/js/fbd/fbd-movement-service.js",
  "./assets/js/fbd/fbd-selection-service.js",
  "./assets/js/fbd/fbd-simulation-engine.js",
  "./assets/js/fbd/fbd-simulation-service.js",
  "./assets/js/fbd/fbd-simulation-view.js",
  "./assets/js/fbd/fbd-wire-geometry.js",
  "./assets/js/fbd/fbd-wiring-service.js",
  "./assets/js/hmi-global-control-v23.js?v=25",
  "./assets/js/ladder/ladder-analog-input-service.js",
  "./assets/js/ladder/ladder-analog-processing-service.js",
  "./assets/js/ladder/ladder-documentation-service.js",
  "./assets/js/ladder/ladder-plc-profile.js",
  "./assets/js/ladder/ladder-wiring-service.js",
  "./assets/js/main.js",
  "./assets/js/pid/pid-fbd-extension.js",
  "./assets/js/pid/pid-ladder-extension.js",
  "./assets/js/shared/analog-block-catalog.js",
  "./assets/js/shared/text-palette.js",
  "./assets/js/webusb-serial-v21.js",
  "./cajetin_pro.html",
  "./diagnostico_usb_android.html",
  "./docs/generated-tests/fbd_pid_pwm_state.json",
  "./docs/generated-tests/ladder_pid_pwm_state.json",
  "./fullscreen-head-patch.html",
  "./hardware/Arduino_USB_OTG/SimuPLC_HMI_USB_OTG.ino",
  "./hardware/ESP32_WebSocket/SimuPLC_ESP32_WebSocket.ino",
  "./hardware/GUIA_CONEXION_HMI.md",
  "./hardware/PROTOCOLO_SIMUPLC_IO_V1.md",
  "./hardware/PRUEBA_ANDROID_I1_Q1_V39.ino",
  "./hardware/PRUEBA_ANDROID_I1_Q1_V40/PRUEBA_ANDROID_I1_Q1_V40.ino",
  "./hardware/PRUEBA_ANDROID_I1_Q1_V41_NO_BLOQUEANTE/PRUEBA_ANDROID_I1_Q1_V41_NO_BLOQUEANTE.ino",
  "./hardware/PRUEBA_I1_Q1_HMI_V14.ino",
  "./hardware/PRUEBA_MODO_GLOBAL_V21.ino",
  "./hardware/PRUEBA_START_FISICO_O_HMI_V17.ino",
  "./hardware/PRUEBA_TANQUE_MOTOR_HMI_V15.ino",
  "./hardware/Servidor_WebSocket_Relay/LEEME.md",
  "./hardware/Servidor_WebSocket_Relay/package.json",
  "./hardware/Servidor_WebSocket_Relay/server.js",
  "./hmi.html",
  "./icons/cursos.png",
  "./icons/icon-144.png",
  "./icons/icon-152.png",
  "./icons/icon-192.png",
  "./icons/icon-384.png",
  "./icons/icon-512.png",
  "./icons/icon-72.png",
  "./icons/icon-96.png",
  "./icons/icon-clean-sim.png",
  "./icons/icon-fbd.png",
  "./icons/icon-ladder.png",
  "./icons/miscursos.png",
  "./icons/tiktok.png",
  "./icons/tutorial_logicsoft.png",
  "./icons/youtube.png",
  "./instalarpc.html",
  "./instalarwindows.html",
  "./manifest.json",
  "./privacy.html",
  "./service-worker.js",
  "./terms.html"
];

self.addEventListener('install', (event) => {
  self.skipWaiting();
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) =>
      Promise.all([
        cache.addAll(EDITOR_SHELL.map(url=>new Request(url,{cache:'reload'}))),
        Promise.allSettled(APP_SHELL.map(url=>cache.add(new Request(url,{cache:'reload'}))))
      ])
    )
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.delete('lsfull-v25-5a89c57')
      .then(() => self.clients.claim())
  );
});

async function localFallback(request, url) {
  const direct = await (await caches.open(CACHE_NAME)).match(request);
  if (direct) return direct;
  // Las URLs internas suelen llevar ?v=...; la copia precargada no.
  const clean = new Request(url.origin + url.pathname, {method:'GET'});
  const cleanHit = await (await caches.open(CACHE_NAME)).match(clean, {ignoreSearch:true});
  if (cleanHit) return cleanHit;
  if (request.mode === 'navigate') return (await (await caches.open(CACHE_NAME)).match('./index.html'));
  return Response.error();
}

async function networkFirst(request, url) {
  try {
    const fresh = await fetch(request, {cache:'no-store'});
    if (fresh && fresh.ok) {
      const cache = await caches.open(CACHE_NAME);
      cache.put(request, fresh.clone()).catch(() => {});
    }
    return fresh;
  } catch (_error) {
    return localFallback(request, url);
  }
}

async function cacheFirst(request, url) {
  const cached = await localFallback(request, url);
  if (cached && cached.type !== 'error') return cached;
  const response = await fetch(request);
  if (response && response.ok) {
    const cache = await caches.open(CACHE_NAME);
    cache.put(request, response.clone()).catch(() => {});
  }
  return response;
}

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  const request = event.request;
  const url = new URL(request.url);

  // APIs externas (Billing/backend/licencias) nunca se falsifican con caché.
  if (url.origin !== self.location.origin) {
    event.respondWith(fetch(request, {cache:'no-store'}));
    return;
  }

  if (!url.href.startsWith(self.registration.scope)) return;
  const isNavigation = request.mode === 'navigate' || url.pathname.endsWith('/') || url.pathname.endsWith('.html');
  event.respondWith(isNavigation ? networkFirst(request, url) : cacheFirst(request, url));
});
