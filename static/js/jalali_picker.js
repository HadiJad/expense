/* =========================================================
   سلامت‌یار — تقویم شمسی (جلالی) برای فیلدهای تاریخ
   کاملاً آفلاین — بدون CDN و بدون وابستگی خارجی.

   (بروزرسانی ۳) بخش پیکرِ ساعتِ قدیمی از این فایل حذف شد؛
   ساعت‌ها فقط با ویجت گردان جدید (static/js/clock_picker.js)
   روی inputهای data-clock="1" کار می‌کنند.

   هر دو حالت انتخاب پشتیبانی می‌شود:
   1) کلیک روی تقویم بازشونده (ویجت زیر input)
   2) تایپ دستی با صفحه‌کلید («۱۴۰۴/۰۸/۱۹» — پارس سمت سرور)

   اتصال خودکار به هر input با کلاس «jalali-input»
   (شامل پنل مدیریت جنگو از طریق templates/admin/base_site.html)
   ========================================================= */
(function () {
    'use strict';

    /* ---------- زبان تقویم: فارسی = جلالی، انگلیسی = میلادی ---------- */
    var LANG = (document.documentElement.getAttribute('lang') || 'fa').toLowerCase();
    var IS_EN = LANG.indexOf('en') === 0;
    var EN_MONTHS = ['January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'];
    var EN_WEEKDAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    var STR = IS_EN
        ? { prev: 'Previous month', next: 'Next month', today: 'Today', clear: 'Clear' }
        : { prev: 'ماه قبل', next: 'ماه بعد', today: 'امروز', clear: 'پاک‌کردن' };

    /* ---------- تبدیل جلالی ↔ میلادی (الگوریتم استاندارد، آفلاین) ---------- */
    var BREAKS = [-61, 9, 38, 199, 426, 686, 756, 818, 1111, 1181, 1210,
        1635, 2060, 2097, 2192, 2262, 2324, 2394, 2456, 3178];

    function div(a, b) { return ~~(a / b); }
    function mod(a, b) { return a - ~~(a / b) * b; }

    function jalCal(jy, withoutLeap) {
        var bl = BREAKS.length, gy = jy + 621, leapJ = -14, jp = BREAKS[0],
            jm, jump = 0, leap, leapG, march, n, i;
        if (jy < jp || jy >= BREAKS[bl - 1]) throw new Error('سال شمسی نامعتبر: ' + jy);
        for (i = 1; i < bl; i += 1) {
            jm = BREAKS[i];
            jump = jm - jp;
            if (jy < jm) break;
            leapJ = leapJ + div(jump, 33) * 8 + div(mod(jump, 33), 4);
            jp = jm;
        }
        n = jy - jp;
        leapJ = leapJ + div(n, 33) * 8 + div(mod(n, 33) + 3, 4);
        if (mod(jump, 33) === 4 && jump - n === 4) leapJ += 1;
        leapG = div(gy, 4) - div((div(gy, 100) + 1) * 3, 4) - 150;
        march = 20 + leapJ - leapG;
        if (!withoutLeap) {
            if (jump - n < 6) n = n - jump + div(jump + 4, 33) * 33;
            leap = mod(mod(n + 1, 33) - 1, 4);
            if (leap === -1) leap = 4;
        }
        return { leap: leap, gy: gy, march: march };
    }

    function g2d(gy, gm, gd) {
        var d = div((gy + div(gm - 8, 6) + 100100) * 1461, 4)
            + div(153 * mod(gm + 9, 12) + 2, 5) + gd - 34840408;
        return d - div(div(gy + 100100 + div(gm - 8, 6), 100) * 3, 4) + 752;
    }

    function d2g(jdn) {
        var j = 4 * jdn + 139361631;
        j = j + div(div(4 * jdn + 183187720, 146097) * 3, 4) * 4 - 3908;
        var i = div(mod(j, 1461), 4) * 5 + 308;
        return {
            gd: div(mod(i, 153), 5) + 1,
            gm: mod(div(i, 153), 12) + 1,
            gy: div(j, 1461) - 100100 + div(8 - (mod(div(i, 153), 12) + 1), 6),
        };
    }

    function j2d(jy, jm, jd) {
        var r = jalCal(jy, true);
        return g2d(r.gy, 3, r.march) + (jm - 1) * 31 - div(jm, 7) * (jm - 7) + jd - 1;
    }

    function d2j(jdn) {
        var g = d2g(jdn), jy = g.gy - 621, r = jalCal(jy, false),
            jdn1f = g2d(g.gy, 3, r.march), k = jdn - jdn1f, jm, jd;
        if (k >= 0) {
            if (k <= 185) {
                jm = 1 + div(k, 31);
                jd = mod(k, 31) + 1;
                return { jy: jy, jm: jm, jd: jd };
            }
            k -= 186;
        } else {
            jy -= 1;
            k += 179;
            if (r.leap === 1) k += 1;
        }
        jm = 7 + div(k, 30);
        jd = mod(k, 30) + 1;
        return { jy: jy, jm: jm, jd: jd };
    }

    function toJalaali(gy, gm, gd) { return d2j(g2d(gy, gm, gd)); }
    function toGregorian(jy, jm, jd) { return d2g(j2d(jy, jm, jd)); }
    function isLeapJalali(jy) { return jalCal(jy, false).leap === 0; }

    /* ---------- نمایش فارسی ---------- */
    var FA_MONTHS = ['فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور',
        'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند'];
    var FA_WEEKDAYS = ['شنبه', 'یکشنبه', 'دوشنبه', 'سه‌شنبه', 'چهارشنبه', 'پنجشنبه', 'جمعه'];

    function faDigits(s) {
        return String(s).replace(/[0-9]/g, function (d) {
            return '۰۱۲۳۴۵۶۷۸۹'[+d];
        });
    }
    function latinDigits(s) {
        return String(s).replace(/[۰-۹]/g, function (d) {
            return String('۰۱۲۳۴۵۶۷۸۹'.indexOf(d));
        }).replace(/[٠-٩]/g, function (d) {
            return String('٠١٢٣٤٥٦٧٨٩'.indexOf(d));
        });
    }

    /* شنبه = ستون اول تقویم */
    function daysInJalaliMonth(jy, jm) {
        if (jm <= 6) return 31;
        if (jm <= 11) return 30;
        return isLeapJalali(jy) ? 30 : 29;
    }

    /* ---------- پارس ورودی تایپی کاربر («۱۴۰۴/۰۸/۱۹») ---------- */
    function parseTypedJalali(text) {
        text = latinDigits(text).trim();
        var m = text.match(/^(\d{3,4})\s*[/\-.]\s*(\d{1,2})\s*[/\-.]\s*(\d{1,2})/);
        if (!m) return null;
        var jy = +m[1], jm = +m[2], jd = +m[3];
        if (jm < 1 || jm > 12 || jd < 1 || jd > daysInJalaliMonth(jy, jm)) return null;
        return { jy: jy, jm: jm, jd: jd };
    }

    function formatJalali(p) {
        return faDigits(p.jy) + '/' + faDigits(('0' + p.jm).slice(-2)) + '/' + faDigits(('0' + p.jd).slice(-2));
    }

    /* ---------- حالت میلادی (انگلیسی) ---------- */
    function daysInGregorianMonth(gy, gm) {
        return new Date(gy, gm, 0).getDate();
    }
    function parseTypedGregorian(text) {
        text = latinDigits(text).trim();
        var m = text.match(/^(\d{4})\s*[/\-.]\s*(\d{1,2})\s*[/\-.]\s*(\d{1,2})/);
        if (!m) return null;
        var gy = +m[1], gm = +m[2], gd = +m[3];
        if (gm < 1 || gm > 12 || gd < 1 || gd > daysInGregorianMonth(gy, gm)) return null;
        return { y: gy, m: gm, d: gd };
    }
    function formatGregorian(p) {
        return p.y + '-' + ('0' + p.m).slice(-2) + '-' + ('0' + p.d).slice(-2);
    }
    /* شنبه = ستون اول تقویم فارسی */
    function weekdayIndexSatFirst(gy, gm, gd) {
        return (new Date(gy, gm - 1, gd).getDay() + 1) % 7; /* Sat(6)+1=0 */
    }
    /* دوشنبه = ستون اول تقویم انگلیسی (R-09) */
    function weekdayIndexMonFirst(gy, gm, gd) {
        return (new Date(gy, gm - 1, gd).getDay() + 6) % 7; /* Mon(1)+6=0 */
    }
    function todayParts() {
        var now = new Date();
        if (!IS_EN) {
            var j = toJalaali(now.getFullYear(), now.getMonth() + 1, now.getDate());
            return { y: j.jy, m: j.jm, d: j.jd };
        }
        return { y: now.getFullYear(), m: now.getMonth() + 1, d: now.getDate() };
    }
    function parseTyped(text) {
        if (IS_EN) return parseTypedGregorian(text);
        var t = parseTypedJalali(text);
        return t ? { y: t.jy, m: t.jm, d: t.jd } : null;
    }

    /* ---------- ویجت تقویم ---------- */
    var openPicker = null;

    function Picker(input) {
        this.input = input;
        this.el = null;
        this.today = todayParts();
        this.viewY = this.today.y;
        this.viewM = this.today.m;
        this.selY = null; this.selM = null; this.selD = null;
        var typed = parseTyped(input.value);
        if (typed) {
            this.viewY = typed.y; this.viewM = typed.m;
            this.selY = typed.y; this.selM = typed.m; this.selD = typed.d;
        }
    }

    Picker.prototype.open = function () {
        var self = this;
        if (openPicker && openPicker !== this) openPicker.close();
        openPicker = this;
        if (!this.el) {
            this.el = document.createElement('div');
            this.el.className = 'jpicker';
            this.el.dir = IS_EN ? 'ltr' : 'rtl';
            document.body.appendChild(this.el);
            this.el.addEventListener('click', function (e) { e.stopPropagation(); });
            this.buildStatic();
        }
        this.el.style.display = 'block';
        this.render();
        this.position();
    };

    Picker.prototype.close = function () {
        if (this.el) { this.el.style.display = 'none'; }
        if (openPicker === this) openPicker = null;
    };

    Picker.prototype.position = function () {
        if (!this.el) return;
        var r = this.input.getBoundingClientRect(),
            scrollY = window.scrollY || document.documentElement.scrollTop,
            scrollX = window.scrollX || document.documentElement.scrollLeft;
        this.el.style.top = (r.bottom + scrollY + 4) + 'px';
        /* در RTL ورودی معمولاً سمت راست است؛ تقویم هم از همان لبه رشد می‌کند */
        var left;
        if (getComputedStyle(this.el).direction === 'rtl') {
            left = r.right + scrollX - this.el.offsetWidth;
        } else {
            left = r.left + scrollX;
        }
        left = Math.max(8, left);
        /* اگر پایین جا نبود، بالای input باز شود */
        var docH = document.documentElement.clientHeight + scrollY;
        if (scrollY + r.bottom + this.el.offsetHeight + 8 > docH && r.top > this.el.offsetHeight) {
            this.el.style.top = (r.top + scrollY - this.el.offsetHeight - 4) + 'px';
        }
        this.el.style.left = left + 'px';
    };

    Picker.prototype.buildStatic = function () {
        var self = this, el = this.el, html = '';
        html += '<div class="jpicker-head">'
            + '<button type="button" class="jp-btn jp-prev" title="' + STR.prev + '">‹</button>'
            + '<div class="jpicker-title"><span class="jp-month"></span> <span class="jp-year"></span></div>'
            + '<button type="button" class="jp-btn jp-next" title="' + STR.next + '">›</button>'
            + '</div>';
        html += '<div class="jpicker-grid"><div class="jpicker-week">';
        (IS_EN ? EN_WEEKDAYS : FA_WEEKDAYS).forEach(function (w) {
            html += '<span class="jp-wd">' + (IS_EN ? w : w.substring(0, 1)) + '</span>';
        });
        html += '</div><div class="jp-days"></div></div>';
        html += '<div class="jpicker-foot">'
            + '<button type="button" class="jp-btn jp-now">' + STR.today + '</button>'
            + '<button type="button" class="jp-btn jp-clear">' + STR.clear + '</button>'
            + '</div>';
        el.innerHTML = html;

        el.querySelector('.jp-prev').addEventListener('click', function () { self.shiftMonth(-1); });
        el.querySelector('.jp-next').addEventListener('click', function () { self.shiftMonth(1); });
        el.querySelector('.jp-year').addEventListener('click', function () { self.shiftMonth(-12); });
        el.querySelector('.jp-year').addEventListener('dblclick', function () { self.shiftMonth(12); });
        el.querySelector('.jp-month').addEventListener('click', function () { self.shiftMonth(12); });
        el.querySelector('.jp-now').addEventListener('click', function () { self.pickNow(); });
        el.querySelector('.jp-clear').addEventListener('click', function () { self.clear(); });

        /* کلیک روی روزها */
        el.querySelector('.jp-days').addEventListener('click', function (e) {
            var td = e.target.closest('.jp-day');
            if (!td || td.classList.contains('jp-muted')) return;
            self.pick(+td.getAttribute('data-jd'));
        });
    };

    Picker.prototype.shiftMonth = function (delta) {
        var y = this.viewY, m = this.viewM + delta;
        if (m < 1) { m += 12; y -= 1; }
        if (m > 12) { m -= 12; y += 1; }
        this.viewY = y; this.viewM = m;
        this.render();
    };

    Picker.prototype.pick = function (day) {
        this.selY = this.viewY; this.selM = this.viewM; this.selD = day;
        this.render();
        this.apply();
        this.close();
        this.input.dispatchEvent(new Event('change', { bubbles: true }));
    };

    Picker.prototype.pickNow = function () {
        var now = todayParts();
        this.today = now;
        this.selY = now.y; this.selM = now.m; this.selD = now.d;
        this.viewY = now.y; this.viewM = now.m;
        this.apply();
        this.close();
        this.input.dispatchEvent(new Event('change', { bubbles: true }));
    };

    Picker.prototype.clear = function () { this.input.value = ''; this.close(); };

    /* نوشتن مقدار در input — قالب همان قالبِ پارس سرور (جلالی در fa، ISO در en) */
    Picker.prototype.apply = function () {
        if (IS_EN) {
            this.input.value = formatGregorian({ y: this.selY, m: this.selM, d: this.selD });
        } else {
            this.input.value = formatJalali({ jy: this.selY, jm: this.selM, jd: this.selD });
        }
        this.input.dispatchEvent(new Event('input', { bubbles: true }));
    };

    Picker.prototype.render = function () {
        var el = this.el;
        var days = el.querySelector('.jp-days');
        var html = '', lead, total, i, d;
        if (!IS_EN) {
            el.querySelector('.jp-month').textContent = FA_MONTHS[this.viewM - 1];
            el.querySelector('.jp-year').textContent = faDigits(this.viewY);
            var first = toGregorian(this.viewY, this.viewM, 1);
            lead = weekdayIndexSatFirst(first.gy, first.gm, first.gd);
            total = daysInJalaliMonth(this.viewY, this.viewM);
            for (i = 0; i < lead; i++) html += '<span class="jp-day jp-muted">·</span>';
            for (d = 1; d <= total; d++) {
                var g = toGregorian(this.viewY, this.viewM, d);
                var isToday = (this.today.y === this.viewY && this.today.m === this.viewM && this.today.d === d);
                var isSel = (this.selD === d && this.selM === this.viewM && this.selY === this.viewY);
                var isFri = weekdayIndexSatFirst(g.gy, g.gm, g.gd) === 6;
                html += '<button type="button" class="jp-day'
                    + (isToday ? ' jp-today' : '')
                    + (isSel ? ' jp-sel' : '')
                    + (isFri ? ' jp-fri' : '')
                    + '" data-jd="' + d + '">' + faDigits(d)
                    + '<span class="jp-gd">' + faDigits(('0' + g.gd).slice(-2)) + '</span></button>';
            }
        } else {
            el.querySelector('.jp-month').textContent = EN_MONTHS[this.viewM - 1];
            el.querySelector('.jp-year').textContent = this.viewY;
            lead = weekdayIndexMonFirst(this.viewY, this.viewM, 1);
            total = daysInGregorianMonth(this.viewY, this.viewM);
            for (i = 0; i < lead; i++) html += '<span class="jp-day jp-muted">·</span>';
            for (d = 1; d <= total; d++) {
                var weekday = new Date(this.viewY, this.viewM - 1, d).getDay();
                var isTodayEn = (this.today.y === this.viewY && this.today.m === this.viewM && this.today.d === d);
                var isSelEn = (this.selD === d && this.selM === this.viewM && this.selY === this.viewY);
                var isWeekend = (weekday === 6 || weekday === 0);
                html += '<button type="button" class="jp-day'
                    + (isTodayEn ? ' jp-today' : '')
                    + (isSelEn ? ' jp-sel' : '')
                    + (isWeekend ? ' jp-fri' : '')
                    + '" data-jd="' + d + '">' + d + '</button>';
            }
        }
        days.innerHTML = html;
    };

    /* ---------- اتصال به inputها ---------- */
    function attach(input) {
        if (input._jalaliPicker) return;
        input._jalaliPicker = new Picker(input);
        var p = input._jalaliPicker;
        input.setAttribute('data-has-jalali-picker', '1');
        input.addEventListener('focus', function () { p.open(); });
        input.addEventListener('click', function (e) {
            e.stopPropagation(); /* بسته‌نشدن تقویم با کلیک روی خود input */
            var typed = parseTyped(input.value);
            if (typed) {               /* تقویم هم‌گام با مقدار تایپی باز شود */
                p.viewY = typed.y; p.viewM = typed.m;
                p.selY = typed.y; p.selM = typed.m; p.selD = typed.d;
                p.render();
            }
        });
        input.addEventListener('keydown', function (e) {
            if (e.key === 'Escape') { p.close(); }
        });
        /* همگام‌سازی تقویم با تایپ دستی */
        input.addEventListener('input', function () {
            var typed = parseTyped(input.value);
            if (typed && openPicker === p) {
                p.viewY = typed.y; p.viewM = typed.m;
                p.selY = typed.y; p.selM = typed.m; p.selD = typed.d;
                p.render();
            }
        });
        /* هم‌ترازی دوباره هنگام اسکرول */
        window.addEventListener('scroll', function () { if (openPicker === p) p.position(); }, true);
        window.addEventListener('resize', function () { if (openPicker === p) p.position(); });
    }

    window.JalaliPicker = {
        init: function (root) {
            var scope = root || document;
            var inputs = scope.querySelectorAll('input.jalali-input');
            Array.prototype.forEach.call(inputs, function (el) {
                /* فقط تقویم تاریخ؛ فیلدهای ساعت (data-clock) با ویجت گردان هستند.
                   در حالت انگلیسی فرم‌ها از input بومی type=date استفاده می‌کنند. */
                if (!el._jalaliPicker && !el.hasAttribute('data-clock')
                    && el.type !== 'date' && el.type !== 'time') attach(el);
            });
        },
        close: function () { if (openPicker) openPicker.close(); },
        /* ابزار تبدیل برای استفاده در جاهای دیگر (ساعت هدر و ...) */
        toJalaali: toJalaali, toGregorian: toGregorian, isLeapJalali: isLeapJalali,
    };

    document.addEventListener('DOMContentLoaded', function () { window.JalaliPicker.init(document); });
    /* تقویم با کلیک بیرون از آن بسته می‌شود (کلیک روی خود input با stopPropagation محافظت شده است) */
    document.addEventListener('click', function () { if (openPicker) openPicker.close(); });
    if (window.htmx) {
        document.addEventListener('htmx:afterSwap', function (e) {
            window.JalaliPicker.init(e.target || document);
        });
        document.addEventListener('htmx:oobAfterSwap', function (e) {
            window.JalaliPicker.init(e.target || document);
        });
    }
})();
