/* =========================================================
   clock_picker.js — ساعت گردان دایره‌ای برای همهٔ فیلدهای ساعت
   (بروزرسانی ۳) — جایگزین پیکر قبلی ساعت؛ کاملاً آفلاین.

   طراحی بر اساس اسکرین‌شات مرجع:
   - برچسب آبی‌فام بالا: ساعت انتخابی (دو بخش قابل‌کلیک: ساعت / دقیقه)
   - صفحهٔ دایره‌ای با تیک‌ها و اعداد فارسی/لاتین
   - عقربهٔ قابل‌کشیدن با نشانگر فیروزه‌ای نوکش
   - دکمهٔ دایره‌ای سبز تأیید + دکمهٔ «الان»

   اتصال خودکار به هر input با data-clock="1" (کلاس clock-input).
   ========================================================= */
(function () {
    'use strict';

    var openPicker = null;

    /* ---------- استرینگ‌های زبان‌آگاه ---------- */
    function isFa() {
        var lang = (document.documentElement.getAttribute('lang') || 'fa').toLowerCase();
        return lang.indexOf('en') !== 0;
    }
    function strings() {
        return isFa()
            ? { hour: 'ساعت', minute: 'دقیقه', ok: 'تأیید', now: 'الان', clear: 'پاک‌کردن' }
            : { hour: 'Hour', minute: 'Minute', ok: 'OK', now: 'Now', clear: 'Clear' };
    }
    function faDigits(s) {
        return String(s).replace(/[0-9]/g, function (d) { return '۰۱۲۳۴۵۶۷۸۹'[+d]; });
    }
    function latinDigits(s) {
        return String(s)
            .replace(/[۰-۹]/g, function (d) { return String('۰۱۲۳۴۵۶۷۸۹'.indexOf(d)); })
            .replace(/[٠-٩]/g, function (d) { return String('٠١٢٣٤٥٦٧٨٩'.indexOf(d)); });
    }
    function two(v) { return ('0' + v).slice(-2); }
    function disp(v) { var s = two(v); return isFa() ? faDigits(s) : s; }

    /* ---------- هندسهٔ دایره ---------- */
    var SIZE = 260, CX = 130, CY = 130, R_TICK_OUT = 112, R_TICK_IN = 102, R_LABEL = 88;

    function polar(angleDeg, radius) {
        var rad = (angleDeg - 90) * Math.PI / 180;
        return { x: CX + radius * Math.cos(rad), y: CY + radius * Math.sin(rad) };
    }

    /* ---------- پارس مقدار input («۱۴:۳۵») ---------- */
    function parseValue(text) {
        var m = latinDigits(text || '').match(/(\d{1,2}):(\d{1,2})/);
        if (!m) return null;
        var h = +m[1], mi = +m[2];
        if (h > 23 || mi > 59) return null;
        return { h: h, m: mi };
    }

    /* ---------- ویجت ---------- */
    function ClockPicker(input) {
        this.input = input;
        this.el = null;
        this.hour = 12;
        this.minute = 0;
        this.mode = 'hour'; /* 'hour' | 'minute' */
        var parsed = parseValue(input.value);
        if (parsed) { this.hour = parsed.h; this.minute = parsed.m; }
        this.build();
    }

    ClockPicker.prototype.build = function () {
        var self = this;
        var el = document.createElement('div');
        el.className = 'cpicker';
        el.setAttribute('dir', isFa() ? 'rtl' : 'ltr');
        el.innerHTML =
            '<div class="cp-top">' +
            '  <div class="cp-pill"><button type="button" class="cp-seg cp-seg-h"></button><span class="cp-colon">:</span><button type="button" class="cp-seg cp-seg-m"></button></div>' +
            '  <div class="cp-top-actions">' +
            '    <button type="button" class="cp-now"></button>' +
            '    <button type="button" class="cp-ok" aria-label="OK"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5l5.5 5.5L20 6.5"/></svg></button>' +
            '  </div>' +
            '</div>' +
            '<svg class="cp-dial" viewBox="0 0 ' + SIZE + ' ' + SIZE + '">' +
            '  <g class="cp-ticks"></g>' +
            '  <g class="cp-labels"></g>' +
            '  <g class="cp-needle"><line x1="' + CX + '" y1="' + CY + '" x2="' + CX + '" y2="' + (CY - (R_TICK_IN - 6)) + '"/><circle class="cp-knob" cx="' + CX + '" cy="' + (CY - (R_TICK_IN - 6)) + '" r="9"/><circle class="cp-knob-inner" cx="' + CX + '" cy="' + (CY - (R_TICK_IN - 6)) + '" r="3.5"/></g>' +
            '  <circle class="cp-center" cx="' + CX + '" cy="' + CY + '" r="4.5"/>' +
            '</svg>';
        document.body.appendChild(el);
        this.el = el;
        el.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
        el.addEventListener('click', function (e) { e.stopPropagation(); });

        var segH = el.querySelector('.cp-seg-h');
        var segM = el.querySelector('.cp-seg-m');
        segH.addEventListener('click', function () { self.setMode('hour'); });
        segM.addEventListener('click', function () { self.setMode('minute'); });
        el.querySelector('.cp-ok').addEventListener('click', function () { self.confirm(); });
        el.querySelector('.cp-now').addEventListener('click', function () { self.pickNow(); });

        var svg = el.querySelector('.cp-dial');
        svg.addEventListener('pointerdown', function (e) {
            svg.setPointerCapture(e.pointerId);
            self.handlePointer(e);
        });
        svg.addEventListener('pointermove', function (e) {
            if (svg.hasPointerCapture && svg.hasPointerCapture(e.pointerId)) self.handlePointer(e);
        });
        svg.addEventListener('pointerup', function (e) {
            if (self.mode === 'hour' && self._dragged) {
                self._dragged = false;
                self.setMode('minute');
            }
        });
        this.renderStatic();
        this.renderValues();
    };

    ClockPicker.prototype.renderStatic = function () {
        var self = this;
        var ticks = this.el.querySelector('.cp-ticks');
        var labels = this.el.querySelector('.cp-labels');
        var html = '', lab = '';
        for (var i = 0; i < 60; i++) {
            var angle = i * 6; /* هر دقیقه = ۶ درجه */
            var major = i % 5 === 0;
            var p1 = polar(angle, R_TICK_OUT);
            var p2 = polar(angle, major ? R_TICK_IN : (R_TICK_IN + 6));
            html += '<line x1="' + p1.x.toFixed(1) + '" y1="' + p1.y.toFixed(1) +
                '" x2="' + p2.x.toFixed(1) + '" y2="' + p2.y.toFixed(1) +
                '" class="' + (major ? 'cp-tick cp-tick-major' : 'cp-tick') + '"/>';
        }
        ticks.innerHTML = html;
        labels.innerHTML = lab; /* برچسب‌ها در renderValues بسته به حالت */
        labels.addEventListener('click', function (e) {
            var t = e.target.closest('.cp-num');
            if (!t) return;
            var v = +t.getAttribute('data-v');
            if (self.mode === 'hour') { self.hour = v; self._dragged = true; }
            else { self.minute = v; self._dragged = true; }
            self.renderValues();
        });
    };

    ClockPicker.prototype.renderLabels = function () {
        var labels = this.el.querySelector('.cp-labels');
        var html = '';
        if (this.mode === 'hour') {
            for (var h = 0; h < 24; h++) {
                var p = polar(h * 15, R_LABEL); /* هر ساعت = ۱۵ درجه */
                html += '<text class="cp-num' + (h === this.hour ? ' cp-num-sel' : '') +
                    '" x="' + p.x.toFixed(1) + '" y="' + p.y.toFixed(1) +
                    '" data-v="' + h + '" text-anchor="middle" dominant-baseline="central">' + disp(h) + '</text>';
            }
        } else {
            for (var m = 0; m < 60; m += 5) {
                var p2 = polar(m * 6, R_LABEL); /* هر ۵ دقیقه */
                html += '<text class="cp-num' + (m === this.minute ? ' cp-num-sel' : '') +
                    '" x="' + p2.x.toFixed(1) + '" y="' + p2.y.toFixed(1) +
                    '" data-v="' + m + '" text-anchor="middle" dominant-baseline="central">' + disp(m) + '</text>';
            }
        }
        labels.innerHTML = html;
    };

    ClockPicker.prototype.setMode = function (mode) {
        this.mode = mode;
        this.renderValues();
    };

    ClockPicker.prototype.renderValues = function () {
        var s = strings();
        var segH = this.el.querySelector('.cp-seg-h');
        var segM = this.el.querySelector('.cp-seg-m');
        segH.textContent = disp(this.hour);
        segM.textContent = disp(this.minute);
        segH.classList.toggle('cp-seg-active', this.mode === 'hour');
        segM.classList.toggle('cp-seg-active', this.mode === 'minute');
        segH.title = s.hour;
        segM.title = s.minute;
        this.el.querySelector('.cp-now').textContent = s.now;
        this.renderLabels();

        /* عقربه */
        var angle = this.mode === 'hour' ? this.hour * 15 : this.minute * 6;
        var tip = polar(angle, R_TICK_IN - 6);
        var g = this.el.querySelector('.cp-needle');
        g.querySelector('line').setAttribute('x2', tip.x.toFixed(1));
        g.querySelector('line').setAttribute('y2', tip.y.toFixed(1));
        var knob = g.querySelector('.cp-knob');
        var knobIn = g.querySelector('.cp-knob-inner');
        knob.setAttribute('cx', tip.x.toFixed(1)); knob.setAttribute('cy', tip.y.toFixed(1));
        knobIn.setAttribute('cx', tip.x.toFixed(1)); knobIn.setAttribute('cy', tip.y.toFixed(1));
    };

    ClockPicker.prototype.handlePointer = function (e) {
        var rect = this.el.querySelector('.cp-dial').getBoundingClientRect();
        var scale = SIZE / rect.width;
        var x = (e.clientX - rect.left) * scale - CX;
        var y = (e.clientY - rect.top) * scale - CY;
        var angle = Math.atan2(y, x) * 180 / Math.PI + 90;
        if (angle < 0) angle += 360;
        if (this.mode === 'hour') {
            this.hour = Math.round(angle / 15) % 24;
        } else {
            this.minute = Math.round(angle / 6) % 60;
        }
        this._dragged = true;
        this.renderValues();
    };

    ClockPicker.prototype.apply = function () {
        this.input.value = disp(this.hour) + ':' + disp(this.minute);
        this.input.dispatchEvent(new Event('input', { bubbles: true }));
        this.input.dispatchEvent(new Event('change', { bubbles: true }));
    };

    ClockPicker.prototype.confirm = function () {
        this.apply();
        this.close();
    };

    ClockPicker.prototype.pickNow = function () {
        var n = new Date();
        this.hour = n.getHours();
        this.minute = n.getMinutes();
        this.renderValues();
        this.apply();
    };

    ClockPicker.prototype.open = function () {
        if (openPicker && openPicker !== this) openPicker.close();
        openPicker = this;
        var parsed = parseValue(this.input.value);
        if (parsed) { this.hour = parsed.h; this.minute = parsed.m; }
        this.mode = 'hour';
        this.el.style.display = 'block';
        this.renderValues();
        this.position();
    };

    ClockPicker.prototype.close = function () {
        if (this.el) this.el.style.display = 'none';
        if (openPicker === this) openPicker = null;
    };

    ClockPicker.prototype.position = function () {
        if (!this.el) return;
        var r = this.input.getBoundingClientRect();
        var scrollY = window.scrollY || document.documentElement.scrollTop;
        var scrollX = window.scrollX || document.documentElement.scrollLeft;
        this.el.style.top = (r.bottom + scrollY + 4) + 'px';
        var left;
        if (getComputedStyle(this.el).direction === 'rtl') {
            left = r.right + scrollX - this.el.offsetWidth;
        } else {
            left = r.left + scrollX;
        }
        left = Math.max(8, left);
        var docH = document.documentElement.clientHeight + scrollY;
        if (scrollY + r.bottom + this.el.offsetHeight + 8 > docH && r.top > this.el.offsetHeight) {
            this.el.style.top = (r.top + scrollY - this.el.offsetHeight - 4) + 'px';
        }
        this.el.style.left = left + 'px';
    };

    /* ---------- اتصال به inputها ---------- */
    function attach(input) {
        if (input._clockPicker) return;
        input._clockPicker = new ClockPicker(input);
        input.setAttribute('data-has-clock-picker', '1');
        input.addEventListener('click', function (e) {
            e.stopPropagation();
            input._clockPicker.open();
        });
        input.addEventListener('focus', function () { input._clockPicker.open(); });
        input.addEventListener('keydown', function (e) {
            if (e.key === 'Escape') input._clockPicker.close();
        });
        var openBtn = document.querySelector('[data-clock-open="' + input.id + '"]');
        if (openBtn) {
            openBtn.addEventListener('click', function (e) {
                e.preventDefault();
                e.stopPropagation();
                input._clockPicker.open();
            });
        }
        window.addEventListener('scroll', function () {
            if (openPicker === input._clockPicker) input._clockPicker.position();
        }, true);
        window.addEventListener('resize', function () {
            if (openPicker === input._clockPicker) input._clockPicker.position();
        });
    }

    window.ClockPicker = {
        init: function (root) {
            var scope = root || document;
            var inputs = scope.querySelectorAll('input[data-clock="1"]');
            Array.prototype.forEach.call(inputs, function (el) { if (!el._clockPicker) attach(el); });
        },
        close: function () { if (openPicker) openPicker.close(); },
    };

    document.addEventListener('DOMContentLoaded', function () { window.ClockPicker.init(document); });
    document.addEventListener('click', function () { if (openPicker) openPicker.close(); });
    if (window.htmx) {
        document.addEventListener('htmx:afterSwap', function (e) { window.ClockPicker.init(e.target || document); });
    }
})();
