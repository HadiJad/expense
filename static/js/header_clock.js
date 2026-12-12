/* =========================================================
   header_clock.js — ساعت و تاریخ زنده در نوار بالای همهٔ صفحات
   (بروزرسانی ۱) — بدون وابستگی خارجی، کاملاً آفلاین.
   fa: تاریخ شمسی + ارقام فارسی — en: تاریخ میلادی + ارقام لاتین.
   از تبدیل جلالیِ jalali_picker.js استفاده می‌کند.
   ========================================================= */
(function () {
    'use strict';

    var FA_MONTHS = ['فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور',
        'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند'];
    var FA_WEEKDAYS = ['شنبه', 'یکشنبه', 'دوشنبه', 'سه‌شنبه', 'چهارشنبه', 'پنجشنبه', 'جمعه'];
    var EN_MONTHS = ['January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'];
    var EN_WEEKDAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

    function faDigits(s) {
        return String(s).replace(/[0-9]/g, function (d) { return '۰۱۲۳۴۵۶۷۸۹'[+d]; });
    }

    function two(v) { return ('0' + v).slice(-2); }

    function isFa() {
        var lang = (document.documentElement.getAttribute('lang') || 'fa').toLowerCase();
        return lang.indexOf('en') !== 0;
    }

    function renderDateFa(now) {
        var j = window.JalaliPicker.toJalaali(now.getFullYear(), now.getMonth() + 1, now.getDate());
        var wd = FA_WEEKDAYS[(now.getDay() + 1) % 7]; /* شنبه اول هفته */
        return wd + ' ' + faDigits(j.jy) + '/' + faDigits(two(j.jm)) + '/' + faDigits(two(j.jd));
    }

    function renderDateEn(now) {
        var wd = EN_WEEKDAYS[now.getDay()];
        return wd + ' ' + now.getFullYear() + '-' + two(now.getMonth() + 1) + '-' + two(now.getDate());
    }

    function renderClock() {
        var dateEl = document.getElementById('clock-date');
        var timeEl = document.getElementById('clock-time');
        if (!dateEl || !timeEl) return;
        var now = new Date();
        var fa = isFa();
        dateEl.textContent = fa ? renderDateFa(now) : renderDateEn(now);
        timeEl.textContent = fa
            ? faDigits(two(now.getHours())) + ':' + faDigits(two(now.getMinutes())) + ':' + faDigits(two(now.getSeconds()))
            : two(now.getHours()) + ':' + two(now.getMinutes()) + ':' + two(now.getSeconds());
    }

    function start() {
        renderClock();
        setInterval(renderClock, 1000);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', start);
    } else {
        start();
    }
})();
