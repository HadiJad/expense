/* =========================================================
   dashboard_chart.js — نمودار میله‌ای هزینه/درآمد داشبورد
   (بروزرسانی ۵) — SVG خالص، بدون هیچ وابستگی خارجی (آفلاین).
   داده از تگ <script type="application/json" id="chart-data"> می‌آید.

   (بروزرسانی ۸) ترسیم واکنش‌گرا: عرض viewBox با عرض واقعی کارت
   هم‌تراز می‌شود تا متن محورها در نمایشگر بزرگ بزرگ/کشیده نشود.
   ========================================================= */
(function () {
    'use strict';

    var dataEl = document.getElementById('chart-data');
    var svg = document.getElementById('chart-svg');
    var emptyEl = document.getElementById('chart-empty');
    var periodEl = document.getElementById('chart-period');
    if (!dataEl || !svg) return;

    var data;
    try { data = JSON.parse(dataEl.textContent); } catch (e) { return; }
    if (!data || !data.labels) return;

    var isFa = !!data.fa;

    function faDigits(s) {
        return String(s).replace(/[0-9]/g, function (d) { return '۰۱۲۳۴۵۶۷۸۹'[+d]; });
    }
    function locNum(v) { return isFa ? faDigits(String(v)) : String(v); }

    /* کوتاه‌سازی مبلغ برای برچسب محور: ۱۲٬۵۰۰٬۰۰۰ → ۱۲٫۵م / 12.5M */
    function shortAmount(v) {
        if (v >= 1000000) {
            var m = (v / 1000000);
            var s = (Math.round(m * 10) / 10).toString();
            s = s.replace('.', isFa ? '٫' : '.');
            return locNum(s) + (isFa ? 'م' : 'M');
        }
        if (v >= 1000) {
            var k = Math.round(v / 1000);
            return locNum(k) + (isFa ? 'هـ' : 'K');
        }
        return locNum(v);
    }

    function metrics() {
        var w = svg.clientWidth || (svg.parentElement ? svg.parentElement.clientWidth : 0) || 960;
        w = Math.max(560, Math.round(w));
        var h = Math.min(380, Math.max(300, Math.round(w * 0.22)));
        return { w: w, h: h };
    }

    function draw() {
        var m = metrics();
        var W = m.w, H = m.h;
        svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);

        var PAD = { top: 14, right: 14, bottom: 26, left: 46 };
        var plotW = W - PAD.left - PAD.right;
        var plotH = H - PAD.top - PAD.bottom;
        var n = data.labels.length;
        var maxValue = Math.max(1, Math.max.apply(null, data.expense.concat(data.income)));
        var hasData = data.expense.some(function (v) { return v > 0; }) ||
                      data.income.some(function (v) { return v > 0; });

        var EXP_COLOR = '#e5484d';
        var INC_COLOR = '#2c9a56';
        var GRID = 'rgba(120,130,160,.22)';
        var INK_SOFT = 'rgba(120,130,160,.9)';

        if (!hasData) {
            if (emptyEl) emptyEl.hidden = false;
            svg.style.display = 'none';
            return;
        }
        if (emptyEl) emptyEl.hidden = true;
        svg.style.display = '';

        var parts = [];

        /* خطوط راهنما + برچسب محور عمودی */
        var gridLines = 4;
        for (var g = 0; g <= gridLines; g++) {
            var val = maxValue * (gridLines - g) / gridLines;
            var y = PAD.top + plotH * g / gridLines;
            parts.push('<line x1="' + PAD.left + '" y1="' + y.toFixed(1) + '" x2="' + (W - PAD.right) + '" y2="' + y.toFixed(1) +
                '" stroke="' + GRID + '" stroke-width="1"' + (g === gridLines ? '' : ' stroke-dasharray="3 4"') + '/>');
            parts.push('<text x="' + (PAD.left - 6) + '" y="' + (y + 3.5).toFixed(1) +
                '" text-anchor="end" font-size="10" fill="' + INK_SOFT + '">' + shortAmount(val) + '</text>');
        }

        /* میله‌ها — دو سری گروهی */
        var slot = plotW / n;
        var barW = Math.max(3, Math.min(14, slot * 0.34));
        for (var i = 0; i < n; i++) {
            var cx = PAD.left + slot * i + slot / 2;
            var exp = data.expense[i], inc = data.income[i];

            if (exp > 0) {
                var hExp = Math.max(2, plotH * exp / maxValue);
                parts.push('<rect class="bar-exp" x="' + (cx - barW - 1).toFixed(1) + '" y="' + (PAD.top + plotH - hExp).toFixed(1) +
                    '" width="' + barW.toFixed(1) + '" height="' + hExp.toFixed(1) + '" rx="2" fill="' + EXP_COLOR + '">' +
                    '<title>' + locNum(data.labels[i]) + ' | ' + (isFa ? 'هزینه' : 'Expense') + ': ' + locNum(exp.toLocaleString('en-US')).replace(/,/g, isFa ? '٬' : ',') + '</title></rect>');
            }
            if (inc > 0) {
                var hInc = Math.max(2, plotH * inc / maxValue);
                parts.push('<rect class="bar-inc" x="' + (cx + 1).toFixed(1) + '" y="' + (PAD.top + plotH - hInc).toFixed(1) +
                    '" width="' + barW.toFixed(1) + '" height="' + hInc.toFixed(1) + '" rx="2" fill="' + INC_COLOR + '">' +
                    '<title>' + locNum(data.labels[i]) + ' | ' + (isFa ? 'درآمد' : 'Income') + ': ' + locNum(inc.toLocaleString('en-US')).replace(/,/g, isFa ? '٬' : ',') + '</title></rect>');
            }

            /* برچسب روز: هر ۲ یا ۳ روز بسته به عرض */
            var step = n > 24 ? 3 : (n > 14 ? 2 : 1);
            if (i % step === 0 || i === n - 1) {
                parts.push('<text x="' + cx.toFixed(1) + '" y="' + (H - 8).toFixed(1) +
                    '" text-anchor="middle" font-size="10" fill="' + INK_SOFT + '">' + data.labels[i] + '</text>');
            }
        }

        svg.innerHTML = parts.join('');
    }

    draw();

    var resizeTimer = null;
    window.addEventListener('resize', function () {
        if (resizeTimer) clearTimeout(resizeTimer);
        resizeTimer = setTimeout(draw, 150);
    });
})();
