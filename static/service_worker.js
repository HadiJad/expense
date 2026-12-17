/* ============================================================
   PWA service-worker — دستیار حساب‌داری

   ⚠️ قرارداد نسخه‌گذاری: CACHE_VERSION باید در هر دیپلوی که فایل‌های
   static تغییر می‌کنند یک واحد افزایش یابد. activate تمام کش‌های
   هم‌خوان با نسخهٔ جاری را نگه می‌دارد و بقیه را حذف می‌کند؛ با
   skipWaiting + clients.claim نسخهٔ جدید در «یک ریلود عادی» کنترل
   را می‌گیرد (بدون hard-reload یا unregister).

   استراتژی کش:
     - HTML/JS/CSS همین مبدا  → network-first با fallback کش (آپدیت‌ها همیشه می‌رسند)
     - فقط assetهای اثرانگشت‌دار (نام هش‌دار از ManifestStaticFilesStorage)
                                 → cache-first مجاز است
     - /health، /api/*، /admin/* → هرگز کش نمی‌شوند (تنها شبکه، بدون respondWith)
     - non-GET                  → مستقیم شبکه، بدون دخالت کش
   ============================================================ */
const CACHE_VERSION = "v18";
const CACHE_NAME = `hazine-pwa-${CACHE_VERSION}`;
const PRECACHE = [
  "/",
  "/offline/",
  "/static/css/styles.css",
  "/static/css/theme.css",
  "/static/css/jalali_picker.css",
  "/static/css/clock_picker.css",
  "/static/css/table-filters.css",
  "/static/js/theme.js",
  "/static/js/profile_menu.js",
  "/static/js/jalali_picker.js",
  "/static/js/clock_picker.js",
  "/static/js/table-filters.js",
  "/static/js/login.js",
  "/static/js/header_clock.js",
  "/static/js/dashboard_chart.js",
  "/static/js/voice_input.js",
  "/static/manifest.json",
  "/static/icons/icon-192.svg",
];

/* مسیرهایی که تحت هیچ شرایطی از کش سرو یا در کش نوشته نمی‌شوند */
const NEVER_CACHE = ["/health", "/api/", "/admin/"];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE))
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((names) =>
        Promise.all(
          names
            .filter((n) => !n.endsWith(CACHE_VERSION))
            .map((n) => caches.delete(n))
        )
      )
      .then(() => self.clients.claim())
  );
});

function isNeverCache(url) {
  return NEVER_CACHE.some(
    (p) => url.pathname === p || url.pathname.startsWith(p)
  );
}

/* asset اثرانگشت‌دار: نام فایل هش‌دار ManifestStaticFilesStorage
   مثل /static/css/styles.ab12cd34ef56.css — فقط این‌ها cache-first مجازند */
function isFingerprinted(url) {
  return /^\/static\/.+\.[0-9a-f]{8,}\.[^./]+$/.test(url.pathname);
}

async function networkFirst(request) {
  try {
    const res = await fetch(request);
    if (res && res.ok) {
      const copy = res.clone();
      caches.open(CACHE_NAME).then((c) => c.put(request, copy));
    }
    return res;
  } catch (err) {
    const hit = await caches.match(request);
    if (hit) return hit;
    throw err;
  }
}

self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET") return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  /* هرگز-کش‌نشدن: بدون respondWith — مرورگر مستقیم شبکه می‌رود و
     هیچ پاسخی (موفق یا خطا) در کش نوشته نمی‌شود */
  if (isNeverCache(url)) return;

  /* ناوبری (HTML) → network-first + fallback آفلاین */
  if (request.mode === "navigate") {
    event.respondWith(
      networkFirst(request).catch(async () => (await caches.match("/offline/")) || Response.error())
    );
    return;
  }

  /* assetهای هش‌دار → cache-first مجاز (نام فایل با هر تغییر محتوا عوض می‌شود) */
  if (isFingerprinted(url)) {
    event.respondWith(
      caches.match(request).then(
        (hit) =>
          hit ||
          fetch(request).then((res) => {
            const copy = res.clone();
            caches.open(CACHE_NAME).then((c) => c.put(request, copy));
            return res;
          })
      )
    );
    return;
  }

  /* بقیهٔ static های خودمان (CSS/JS بدون اثرانگشت) و media →
     network-first با fallback کش: آپدیت‌ها در همان ریلود عادی می‌رسند */
  if (url.pathname.startsWith("/static/") || url.pathname.startsWith("/media/")) {
    event.respondWith(networkFirst(request).catch(() => Response.error()));
    return;
  }

  /* سایر GETهای هم‌مبدا → network-first با fallback کش */
  event.respondWith(networkFirst(request).catch(() => Response.error()));
});
