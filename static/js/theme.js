/* theme.js — سوییچ پوستهٔ روشن/تاریک (وانیلا، بدون وابستگی)
 * قانون:
 *   ۱) انتخاب ذخیره‌شدهٔ کاربر در localStorage (کلید: theme) اولویت دارد.
 *   ۲) در اولین بازدید، preferans سیستم‌عامل (prefers-color-scheme) اعمال می‌شود.
 * اسکریپت ضد-FOUC در <head> همین منطق را قبل از لود CSS اجرا می‌کند.
 */
(function () {
  "use strict";

  var root = document.documentElement;
  var BRAND_COLORS = { light: "#4338ca", dark: "#12141c" };

  function isFa() {
    var lang = (root.getAttribute("lang") || "fa").toLowerCase();
    return lang.indexOf("en") !== 0;
  }

  function readSaved() {
    try {
      var t = localStorage.getItem("theme");
      return (t === "dark" || t === "light") ? t : null;
    } catch (e) { return null; }
  }

  function systemTheme() {
    return (window.matchMedia &&
            window.matchMedia("(prefers-color-scheme: dark)").matches) ? "dark" : "light";
  }

  function current() {
    return root.getAttribute("data-theme") === "dark" ? "dark" : "light";
  }

  function apply(theme, animate) {
    if (animate) {
      root.classList.add("theme-anim");
      window.setTimeout(function () { root.classList.remove("theme-anim"); }, 300);
    }
    root.setAttribute("data-theme", theme);

    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", BRAND_COLORS[theme]);

    var btn = document.getElementById("theme-toggle");
    if (btn) {
      var label = theme === "dark"
        ? (btn.getAttribute("data-label-light") ||
           (isFa() ? "تغییر به حالت روشن" : "Switch to light mode"))
        : (btn.getAttribute("data-label-dark") ||
           (isFa() ? "تغییر به حالت تاریک" : "Switch to dark mode"));
      btn.setAttribute("aria-label", label);
      btn.setAttribute("title", label);
    }
  }

  function toggle() {
    var next = current() === "dark" ? "light" : "dark";
    try { localStorage.setItem("theme", next); } catch (e) { /* حالت خصوصی مرورگر */ }
    apply(next, true);
  }

  var btn = document.getElementById("theme-toggle");
  if (btn) btn.addEventListener("click", toggle);

  /* اگر کاربر هنوز انتخاب صریحی ثبت نکرده، تغییر preferans سیستم را دنبال کن */
  if (window.matchMedia) {
    var mq = window.matchMedia("(prefers-color-scheme: dark)");
    var onChange = function (e) {
      if (readSaved() === null) apply(e.matches ? "dark" : "light", true);
    };
    if (mq.addEventListener) mq.addEventListener("change", onChange);
    else if (mq.addListener) mq.addListener(onChange); // مرورگرهای قدیمی‌تر
  }

  /* هم‌گام‌سازی رنگ نوار/متن alt-برچسب پس از هر لود */
  apply(readSaved() || systemTheme(), false);
})();
