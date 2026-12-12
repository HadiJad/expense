/* =========================================================
   voice_input.js — ورود صوتی مقادیر فرم هزینه (بروزرسانی ۶)

   جریان کار طبق نیاز کاربر:
   ۱) تیک «ورود صوتی» فعال می‌شود → پنل با پرسش ظاهر می‌شود
   ۲) جملهٔ نمونه نمایش داده می‌شود که کاربر از روی آن بخواند:
      «در تاریخ … ساعت … دسته … شرح سند … تعداد … قیمت واحد … یادداشت …»
   ۳) صدای کاربر (Web Speech API) یا متن تایپی پارس و فیلدها
      به‌صورت خودکار پر می‌شوند
   ۴) اگر دسته گفته‌شده در لیست دسته‌ها نبود، قبل از تأیید پیغام
      «دسته باید از لیست دسته انتخاب شود» نمایش داده می‌شود
   ۵) مقادیر قبل از ذخیره در فیلدها قرار می‌گیرند و با تأیید کاربر
      (دکمهٔ «تأیید و ذخیره») ذخیره می‌شوند
   ========================================================= */
(function () {
    'use strict';

    var $ = function (id) { return document.getElementById(id); };
    var BOX = $('voice-box');
    if (!BOX) return;

    var enableChk = $('voice-enable'),
        panel = $('voice-panel'),
        micBtn = $('voice-mic'),
        micLabel = $('voice-mic-label'),
        unsupported = $('voice-unsupported'),
        transcriptEl = $('voice-transcript'),
        fillBtn = $('voice-fill'),
        confirmBox = $('voice-confirm'),
        saveBtn = $('voice-save'),
        cancelBtn = $('voice-cancel'),
        errorBox = $('voice-error'),
        catErrMsgEl = $('voice-error-cat-msg'),
        form = $('expense-form');

    var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    var rec = null, listening = false;

    /* راهنمای رفع بلاک بودن میکروفون (بروزرسانی ۷) */
    var helpBox = $('voice-mic-help'),
        helpHttp = $('mic-help-http'),
        retryBtn = $('voice-retry');

    function isFa() {
        var lang = (document.documentElement.getAttribute('lang') || 'fa').toLowerCase();
        return lang.indexOf('en') !== 0;
    }

    /* میکروفون فقط در «زمینهٔ امن» کار می‌کند: https:// یا localhost.
       اگر سایت با http:// (IP ساده) باز شود، کروم اجازهٔ میکروفون
       را حتی پس از Allow کردن هم نمی‌دهد؛ باید به کاربر اعلام شود. */
    function isSecure() {
        return window.isSecureContext === true;
    }

    /* وضعیت دسترسی میکروفون در کروم: granted / prompt / denied */
    function micPermission(cb) {
        try {
            if (navigator.permissions && navigator.permissions.query) {
                navigator.permissions.query({ name: 'microphone' }).then(
                    function (st) { cb(st && st.state ? st.state : 'unknown'); },
                    function () { cb('unknown'); }
                );
            } else {
                cb('unknown');
            }
        } catch (e) { cb('unknown'); }
    }

    /* ---------- نرمال‌سازی متن (ارقام/حروف عربی→فارسی/لاتین) ---------- */
    var AR_DIGITS = '۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩';
    function normalize(text) {
        return String(text || '')
            .replace(/[يى]/g, 'ی')
            .replace(/[ك]/g, 'ک')
            .replace(/[۰-۹]/g, function (d) { return String('۰۱۲۳۴۵۶۷۸۹'.indexOf(d)); })
            .replace(/[٠-٩]/g, function (d) { return String('٠١٢٣٤٥٦٧٨٩'.indexOf(d)); })
            .replace(/[٬،]/g, ' ')
            .replace(/\s+/g, ' ')
            .trim();
    }
    function faDigits(s) {
        return String(s).replace(/[0-9]/g, function (d) { return '۰۱۲۳۴۵۶۷۸۹'[+d]; });
    }
    function dispNum(s) { return isFa() ? faDigits(String(s)) : String(s); }

    /* ---------- عدد به حروف فارسی → رقم ---------- */
    var NUM_WORDS = {
        'صفر': 0, 'یک': 1, 'یه': 1, 'دو': 2, 'سه': 3, 'چهار': 4, 'پنج': 5,
        'شش': 6, 'شیش': 6, 'هفت': 7, 'هشت': 8, 'نه': 9, 'ده': 10,
        'یازده': 11, 'دوازده': 12, 'سیزده': 13, 'چهارده': 14,
        'پانزده': 15, 'پونزده': 15, 'شانزده': 16, 'شونزده': 16,
        'هفده': 17, 'هجده': 18, 'هیجده': 18, 'نوزده': 19,
        'بیست': 20, 'سی': 30, 'چهل': 40, 'پنجاه': 50, 'شصت': 60,
        'هفتاد': 70, 'هشتاد': 80, 'نود': 90,
        'صد': 100, 'دویست': 200, 'سیصد': 300, 'چهارصد': 400, 'پانصد': 500,
        'ششصد': 600, 'هفتصد': 700, 'هشتصد': 800, 'نهصد': 900,
        'هزار': 1000, 'میلیون': 1000000,
    };

    function wordsToNumber(raw) {
        if (!raw) return null;
        /* توجه: \b در JS با حروف فارسی کار نمی‌کند؛ حرف ربط «و» را در حلقه رد می‌کنیم */
        var tokens = raw.split(/\s+/);
        var total = 0, current = 0, sawAny = false;
        for (var i = 0; i < tokens.length; i++) {
            var token = tokens[i].replace(/[،٬]/g, '');
            if (!token || token === 'و' || token === 'تومان' || token === 'ریال') continue;
            if (/^\d+$/.test(token)) {
                current += parseInt(token, 10);
                sawAny = true;
                continue;
            }
            var v = NUM_WORDS[token];
            if (v === undefined) return null; /* واژهٔ ناشناخته → پارس عددی شکست */
            sawAny = true;
            if (v >= 1000) {
                current = (current || 1) * v;
                total += current;
                current = 0;
            } else {
                current += v;
            }
        }
        if (!sawAny) return null;
        return total + current;
    }

    /* استخراج عدد: حروف، ارقام، یا ترکیبی */
    function parseNumberText(raw) {
        raw = normalize(raw);
        if (!raw) return null;
        var digitsOnly = raw.replace(/[^\d]/g, '');
        if (digitsOnly) return parseInt(digitsOnly, 10);
        return wordsToNumber(raw);
    }

    /* ---------- پارس تاریخ ---------- */
    var FA_MONTH_IDX = {};
    ['فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور',
        'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند'].forEach(function (m, i) {
            FA_MONTH_IDX[m] = i + 1;
        });

    function parseDateText(raw) {
        raw = normalize(raw);
        if (!raw) return null;
        if (raw === 'امروز' || raw === 'today') {
            var nowJ = window.JalaliPicker
                ? window.JalaliPicker.toJalaali(new Date().getFullYear(), new Date().getMonth() + 1, new Date().getDate())
                : null;
            if (!nowJ) return null;
            return { y: nowJ.jy, m: nowJ.jm, d: nowJ.jd, jalali: true };
        }
        /* قالب عددی: 1405/09/11 */
        var m = raw.match(/(\d{3,4})\s*[\/\-.]\s*(\d{1,2})\s*[\/\-.]\s*(\d{1,2})/);
        if (m) {
            return { y: +m[1], m: +m[2], d: +m[3], jalali: +m[1] < 1600 };
        }
        /* «۱۱ آذر ۱۴۰۵» یا «آذر ۱۱ ۱۴۰۵» */
        var words = raw.split(' ');
        var day = null, month = null, year = null;
        for (var i = 0; i < words.length; i++) {
            var w = words[i];
            if (FA_MONTH_IDX[w]) month = FA_MONTH_IDX[w];
            else if (/^\d{1,2}$/.test(w) && day === null) day = +w;
            else if (/^\d{3,4}$/.test(w)) year = +w;
            else {
                var asNum = wordsToNumber(w);
                if (asNum !== null && day === null && asNum <= 31) day = asNum;
            }
        }
        if (month && day && year) return { y: year, m: month, d: day, jalali: year < 1600 };
        return null;
    }

    function formatDateValue(datePart) {
        if (!datePart) return '';
        if (datePart.jalali && !isFa()) {
            /* در انگلیسی سال بزرگ از ۱۶۰۰ به بالا میلادی تفسیر می‌شود؛ همان عدد ISO */
            var iso = datePart.y + '/' + ('0' + datePart.m).slice(-2) + '/' + ('0' + datePart.d).slice(-2);
            return iso;
        }
        if (!datePart.jalali) {
            /* سال میلادی گفته شده → ISO برای پارس سرور (year>1600) */
            return datePart.y + '-' + ('0' + datePart.m).slice(-2) + '-' + ('0' + datePart.d).slice(-2);
        }
        return dispNum(datePart.y) + '/' + dispNum(('0' + datePart.m).slice(-2)) + '/' + dispNum(('0' + datePart.d).slice(-2));
    }

    /* ---------- پارس ساعت ---------- */
    function parseTimeText(raw) {
        raw = normalize(raw);
        if (!raw) return null;
        var m = raw.match(/(\d{1,2})\s*:\s*(\d{1,2})/);
        if (!m) m = raw.match(/(\d{1,2})\s+و\s+(\d{1,2})/);
        if (!m) return null;
        var h = +m[1], mi = +m[2];
        if (h > 23 || mi > 59) return null;
        return { h: h, m: mi };
    }

    function formatTimeValue(timePart) {
        if (!timePart) return '';
        return dispNum(('0' + timePart.h).slice(-2)) + ':' + dispNum(('0' + timePart.m).slice(-2));
    }

    /* ---------- برش جمله بر اساس کلیدواژه‌ها ---------- */
    var MARKERS_FA = ['در تاریخ', 'ساعت', 'دسته', 'شرح سند', 'تعداد', 'قیمت واحد', 'یادداشت'];
    var MARKERS_EN = ['on date', 'at time', 'time', 'category', 'description', 'quantity', 'unit price', 'note'];

    function sliceSentence(text) {
        var markers = isFa() ? MARKERS_FA : MARKERS_EN;
        var positions = [];
        var pos = 0;
        for (var i = 0; i < markers.length; i++) {
            var idx = text.indexOf(markers[i], pos);
            if (idx === -1) continue;
            positions.push({ key: i, start: idx, end: idx + markers[i].length });
            pos = idx + markers[i].length;
        }
        /* اگر نسخهٔ فارسی کامل پیدا نشد، کلیدواژه‌های دیگر زبان را هم امتحان کن */
        if (positions.length < 4) {
            markers = isFa() ? MARKERS_EN : MARKERS_FA;
            positions = [];
            pos = 0;
            for (var j = 0; j < markers.length; j++) {
                var idx2 = text.indexOf(markers[j], pos);
                if (idx2 === -1) continue;
                positions.push({ key: j, start: idx2, end: idx2 + markers[j].length });
                pos = idx2 + markers[j].length;
            }
        }
        var out = {};
        for (var k = 0; k < positions.length; k++) {
            var cur = positions[k];
            var stop = text.length;
            for (var n = k + 1; n < positions.length; n++) {
                if (positions[n].start >= cur.end) { stop = positions[n].start; break; }
            }
            var keyName = (isFa() ? MARKERS_FA : MARKERS_EN)[cur.key];
            out[keyName] = text.slice(cur.end, stop).replace(/^[\s:،٬-]+|[\s،٬]+$/g, '');
        }
        return out;
    }

    /* ---------- دسته ---------- */
    function categoryOptions() {
        var sel = $('id_category');
        if (!sel) return [];
        var opts = [];
        for (var i = 0; i < sel.options.length; i++) {
            var o = sel.options[i];
            if (o.value === '') continue;
            opts.push({ value: o.value, text: o.textContent.trim() });
        }
        return opts;
    }

    function matchCategory(raw) {
        raw = normalize(raw).replace(/^دسته\s*/, '').trim();
        if (!raw) return null;
        var opts = categoryOptions();
        for (var i = 0; i < opts.length; i++) {
            if (normalize(opts[i].text) === raw) return opts[i];
        }
        for (var j = 0; j < opts.length; j++) {
            var t = normalize(opts[j].text);
            if (t.indexOf(raw) !== -1 || raw.indexOf(t) !== -1) return opts[j];
        }
        return null;
    }

    var parsedCategory = null; /* نتیجهٔ آخرین پارس برای اعتبارسنجی زنده */

    function showError(msg) {
        errorBox.textContent = msg;
        errorBox.hidden = false;
    }
    function hideError() {
        errorBox.hidden = true;
        errorBox.textContent = '';
    }

    /* ---------- نمایش راهنمای میکروفون ---------- */
    function showMicHelp() {
        if (helpHttp) helpHttp.hidden = isSecure(); /* فقط در http:// دیده شود */
        hideError();
        confirmBox.hidden = true;
        if (helpBox) helpBox.hidden = false;
        if (helpBox && helpBox.scrollIntoView) helpBox.scrollIntoView({ block: 'center', behavior: 'smooth' });
    }
    function hideMicHelp() {
        if (helpBox) helpBox.hidden = true;
    }

    /* ---------- پرکردن فیلدها از متن ---------- */
    function fillFromText() {
        hideError();
        confirmBox.hidden = true;
        parsedCategory = null;

        var text = normalize(transcriptEl.value);
        if (!text) {
            showError(isFa() ? 'متنی برای پارس وجود ندارد؛ جمله را ضبط یا تایپ کنید.' : 'No text to parse; record or type the sentence.');
            return false;
        }
        var parts = sliceSentence(text);

        /* تاریخ */
        if (parts['در تاریخ'] !== undefined || parts['on date'] !== undefined) {
            var datePart = parseDateText(parts['در تاریخ'] !== undefined ? parts['در تاریخ'] : parts['on date']);
            var dateInput = $('id_date');
            if (datePart && dateInput) {
                dateInput.value = formatDateValue(datePart);
                dateInput.dispatchEvent(new Event('change', { bubbles: true }));
            }
        }

        /* ساعت */
        var timeRaw = parts['ساعت'] !== undefined ? parts['ساعت'] : parts['time'];
        if (timeRaw !== undefined && timeRaw !== '') {
            var timePart = parseTimeText(timeRaw);
            var timeInput = $('id_time');
            if (timePart && timeInput) {
                timeInput.value = formatTimeValue(timePart);
                timeInput.dispatchEvent(new Event('change', { bubbles: true }));
            }
        }

        /* دسته + اعتبارسنجی لیست */
        var catRaw = parts['دسته'] !== undefined ? parts['دسته'] : parts['category'];
        var catInput = $('id_category');
        if (catRaw !== undefined && catInput) {
            var matched = matchCategory(catRaw);
            if (matched) {
                catInput.value = matched.value;
                parsedCategory = matched;
            } else {
                parsedCategory = null;
                /* پیغام قبل از تأیید: دسته باید از لیست انتخاب شود */
                showError(catErrMsgEl ? catErrMsgEl.textContent.trim()
                    : (isFa() ? 'دسته باید از لیست دسته انتخاب شود.' : 'The category must be selected from the category list.'));
            }
        }

        /* شرح سند */
        var descRaw = parts['شرح سند'] !== undefined ? parts['شرح سند'] : parts['description'];
        var itemInput = $('id_item_name');
        if (descRaw !== undefined && itemInput && descRaw !== '') {
            itemInput.value = descRaw;
        }

        /* تعداد */
        var qtyRaw = parts['تعداد'] !== undefined ? parts['تعداد'] : parts['quantity'];
        var qtyInput = $('id_qty');
        if (qtyRaw !== undefined && qtyInput && qtyRaw !== '') {
            var qtyNum = parseNumberText(qtyRaw);
            if (qtyNum !== null) qtyInput.value = dispNum(qtyNum);
        }

        /* قیمت واحد */
        var priceRaw = parts['قیمت واحد'] !== undefined ? parts['قیمت واحد'] : parts['unit price'];
        var priceInput = $('id_unit_price');
        if (priceRaw !== undefined && priceInput && priceRaw !== '') {
            var priceNum = parseNumberText(priceRaw);
            if (priceNum !== null) priceInput.value = dispNum(priceNum);
        }

        /* یادداشت — «خالی» یعنی خالی بماند */
        var noteRaw = parts['یادداشت'] !== undefined ? parts['یادداشت'] : parts['note'];
        var noteInput = $('id_note');
        if (noteRaw !== undefined && noteInput) {
            var cleaned = noteRaw.trim();
            if (/^(خالی|ندارد|هیچ|empty|none|no|blank)$/i.test(cleaned) || cleaned === '') {
                noteInput.value = '';
            } else {
                noteInput.value = cleaned;
            }
        }

        /* مرحلهٔ تأیید پیش از ذخیره */
        if (errorBox.hidden) {
            confirmBox.hidden = false;
            if (confirmBox.scrollIntoView) confirmBox.scrollIntoView({ block: 'center', behavior: 'smooth' });
        } else {
            confirmBox.hidden = true;
        }
        return errorBox.hidden;
    }

    /* ---------- شروع/توقف ضبط ---------- */
    function stopListening() {
        listening = false;
        if (rec) { try { rec.stop(); } catch (e) {} }
        micBtn.classList.remove('listening');
        if (micLabel) micLabel.textContent = micBtn.getAttribute('data-start-label') || micLabel.textContent;
        /* تلاش خودکار برای پرکردن فیلدها پس از توقف ضبط */
        if (transcriptEl.value.trim()) fillFromText();
    }

    function beginRecognition() {
        rec = new SR();
        rec.lang = isFa() ? 'fa-IR' : 'en-US';
        rec.continuous = true;
        rec.interimResults = true;
        var finalText = transcriptEl.value.trim();

        rec.onresult = function (event) {
            var interim = '';
            for (var i = event.resultIndex; i < event.results.length; i++) {
                var res = event.results[i];
                if (res.isFinal) {
                    finalText = (finalText ? finalText + ' ' : '') + res[0].transcript.trim();
                } else {
                    interim += res[0].transcript;
                }
            }
            transcriptEl.value = (finalText + (interim ? ' ' + interim : '')).trim();
        };
        rec.onerror = function (event) {
            if (event.error === 'not-allowed' || event.error === 'service-not-allowed') {
                /* میکروفون بلاک است → راهنمای قدم‌به‌قدم فعال‌سازی */
                listening = false;
                micBtn.classList.remove('listening');
                if (micLabel) micLabel.textContent = micBtn.getAttribute('data-start-label') || micLabel.textContent;
                showMicHelp();
            } else if (event.error === 'no-speech') {
                showError(isFa() ? 'صدایی شنیده نشد؛ دوباره تلاش کنید.' : 'No speech detected; try again.');
            } else if (event.error === 'network') {
                showError(isFa() ? 'سرویس تبدیل صدا به متن در دسترس نیست؛ جمله را تایپ کنید.' : 'The speech service is unavailable; type the sentence instead.');
            }
        };
        rec.onend = function () {
            if (listening) stopListening();
        };
        try {
            rec.start();
            listening = true;
            micBtn.classList.add('listening');
            micLabel.textContent = micBtn.getAttribute('data-stop-label') || micLabel.textContent;
        } catch (e) {
            unsupported.hidden = false;
        }
    }

    function startListening() {
        if (!SR) {
            unsupported.hidden = false;
            return;
        }
        hideError();
        confirmBox.hidden = true;
        /* ۱) صفحهٔ http:// است؟ میکروفون اصلاً کار نمی‌کند → راهنما */
        if (!isSecure()) {
            showMicHelp();
            return;
        }
        /* ۲) میکروفون در تنظیمات کروم بلاک است؟ → راهنما (بدون درخواست بی‌فایده) */
        micPermission(function (state) {
            if (state === 'denied') {
                showMicHelp();
                return;
            }
            hideMicHelp();
            beginRecognition();
        });
    }

    /* ---------- رویدادها ---------- */
    enableChk.addEventListener('change', function () {
        panel.hidden = !enableChk.checked;
        if (enableChk.checked) {
            /* تشخیص زودهنگام: اگر میکروفون بلاک باشد یا صفحه http باشد،
               راهنما قبل از فشردن «شروع ضبط» نمایش داده می‌شود */
            micPermission(function (state) {
                if (!enableChk.checked) return;
                if (state === 'denied' || !isSecure()) showMicHelp();
            });
        } else {
            if (listening) stopListening();
            hideError();
            hideMicHelp();
            confirmBox.hidden = true;
        }
    });

    micBtn.addEventListener('click', function () {
        if (listening) stopListening();
        else startListening();
    });

    /* دکمهٔ «تلاش دوباره»: پس از Allow کردن میکروفون در کروم */
    if (retryBtn) {
        retryBtn.addEventListener('click', function () {
            startListening();
        });
    }

    fillBtn.addEventListener('click', fillFromText);

    /* تغییر دستی دسته → اعتبارسنجی دوباره و آزادشدن تأیید */
    var catSelect = $('id_category');
    if (catSelect) {
        catSelect.addEventListener('change', function () {
            if (errorBox.hidden || confirmBox.hidden) return;
            if (catSelect.value) {
                hideError();
                confirmBox.hidden = false;
            }
        });
    }

    /* تأیید نهایی کاربر → ذخیره */
    saveBtn.addEventListener('click', function () {
        if (!parsedCategory && catSelect && !catSelect.value) {
            showError(catErrMsgEl ? catErrMsgEl.textContent.trim()
                : (isFa() ? 'دسته باید از لیست دسته انتخاب شود.' : 'The category must be selected from the category list.'));
            return;
        }
        hideError();
        if (listening) stopListening();
        form.submit();
    });

    cancelBtn.addEventListener('click', function () {
        confirmBox.hidden = true;
    });

    /* برچسب‌های دکمهٔ میکروفون از data-attribute (ترجمه‌پذیر) */
    var micSpan = micBtn.querySelector('span');
    micBtn.setAttribute('data-start-label', micSpan.textContent);
    micBtn.setAttribute('data-stop-label', micBtn.getAttribute('data-stop-label') || micSpan.textContent);
})();
