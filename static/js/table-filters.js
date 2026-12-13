/* Table filters.
   1) Client-side filter rows for small/config tables marked with
      data-client-filter: values filter the rows instantly.
   2) Server-side GET filter forms (form.filter-note / form[data-auto-filter]):
      any field that receives a value submits the form automatically; text
      fields are debounced, and there is no "Filter" button anywhere. */
(function () {
  'use strict';

  function normalize(text) {
    return String(text || '')
      .toLocaleLowerCase()
      .replace(/[۰-۹]/g, function (d) { return String('۰۱۲۳۴۵۶۷۸۹'.indexOf(d)); })
      .replace(/[٠-٩]/g, function (d) { return String('٠١٢٣٤٥٦٧٨٩'.indexOf(d)); })
      .trim();
  }

  function init(table) {
    if (table._clientFilterReady) return;
    table._clientFilterReady = true;

    var row = table.querySelector('tr.filter-row');
    if (!row) return;
    var inputs = Array.prototype.slice.call(
      row.querySelectorAll('input[data-col], select[data-col]')
    );
    if (!inputs.length) return;

    var bodyRows = [];
    Array.prototype.forEach.call(table.tBodies, function (body) {
      Array.prototype.forEach.call(body.rows, function (tr) {
        if (!tr.classList.contains('filter-row') && !tr.classList.contains('empty-row')) {
          bodyRows.push(tr);
        }
      });
    });

    function cellText(cell) {
      var select = cell.querySelector('select, input');
      if (select) {
        if (select.tagName === 'SELECT') {
          return select.options[select.selectedIndex] ? select.options[select.selectedIndex].text : '';
        }
        if (select.type === 'checkbox') {
          return select.checked ? 'on' : 'off';
        }
      }
      return cell.textContent;
    }

    function apply() {
      bodyRows.forEach(function (tr) {
        var visible = inputs.every(function (input) {
          var needle = normalize(input.value);
          if (!needle) return true;
          var idx = parseInt(input.getAttribute('data-col'), 10);
          var cell = tr.cells[idx];
          if (!cell) return true;
          return normalize(cellText(cell)).indexOf(needle) !== -1;
        });
        tr.hidden = !visible;
      });
    }

    inputs.forEach(function (input) {
      input.addEventListener('input', apply);
      input.addEventListener('change', apply);
    });

    var clear = row.querySelector('[data-clear-table]');
    if (clear) {
      clear.addEventListener('click', function () {
        inputs.forEach(function (input) { input.value = ''; });
        apply();
      });
    }

    var form = table.closest('form');
    if (form) {
      form.addEventListener('reset', function () {
        setTimeout(function () {
          inputs.forEach(function (input) { input.value = ''; });
          apply();
        }, 0);
      });
    }
  }

  function initAll() {
    Array.prototype.forEach.call(
      document.querySelectorAll('table[data-client-filter]'),
      init
    );
  }

  /* Server-side filter forms: apply automatically as soon as a field gets a
     value (text fields are debounced while typing; selects and date/time
     pickers submit immediately). No submit button is needed anywhere. */
  var AUTO_DELAY = 600;
  var FOCUS_KEY = 'hazine-auto-filter-focus';

  function digits(text) {
    return String(text || '')
      .replace(/[۰-۹]/g, function (d) { return String('۰۱۲۳۴۵۶۷۸۹'.indexOf(d)); })
      .replace(/[٠-٩]/g, function (d) { return String('٠١٢٣٤٥٦٧٨٩'.indexOf(d)); });
  }

  /* Date/time fields submit only when the value is complete, so the page
     does not reload in the middle of typing. */
  function valueReady(el) {
    var value = String(el.value || '').trim();
    if (!value) return true;
    if (el.hasAttribute('data-jalali-datepicker')) {
      return /^\d{3,4}\s*[\/\-.]\s*\d{1,2}\s*[\/\-.]\s*\d{1,2}$/.test(digits(value));
    }
    if (el.getAttribute('data-clock') === '1') {
      return /^\d{1,2}:\d{2}$/.test(digits(value));
    }
    return true;
  }

  function isRestorable(el) {
    if (!el || el.tagName !== 'INPUT' || !el.name) return false;
    if (el.hasAttribute('data-jalali-datepicker') || el.getAttribute('data-clock') === '1') {
      return false; /* focusing these would open the calendar/clock */
    }
    var type = (el.type || 'text').toLowerCase();
    return type === 'text' || type === 'search' || type === 'number' || type === 'tel';
  }

  function rememberFocus() {
    var el = document.activeElement;
    if (!isRestorable(el)) return;
    try {
      sessionStorage.setItem(FOCUS_KEY, JSON.stringify({
        name: el.name,
        start: el.selectionStart,
        end: el.selectionEnd
      }));
    } catch (e) { /* browser private mode */ }
  }

  function restoreFocus() {
    var raw = null;
    try {
      raw = sessionStorage.getItem(FOCUS_KEY);
      if (raw) sessionStorage.removeItem(FOCUS_KEY);
    } catch (e) { return; }
    if (!raw) return;
    var saved;
    try { saved = JSON.parse(raw); } catch (e) { return; }
    if (!saved || !saved.name) return;
    var el = document.getElementsByName(saved.name)[0];
    if (!isRestorable(el)) return;
    el.focus({ preventScroll: false });
    try {
      if (typeof saved.start === 'number') el.setSelectionRange(saved.start, saved.end);
    } catch (e) { /* type=number */ }
  }

  function setupAutoForm(form) {
    if (form._autoFilterReady) return;
    form._autoFilterReady = true;

    var timer = null;
    var submitting = false;

    function submitNow() {
      if (submitting) return;
      var ready = true;
      Array.prototype.forEach.call(form.elements, function (el) {
        if (!el.name || el.disabled) return;
        if (!valueReady(el)) ready = false;
      });
      if (!ready) return;
      submitting = true;
      if (timer) { clearTimeout(timer); timer = null; }
      rememberFocus();
      if (typeof form.requestSubmit === 'function') {
        form.requestSubmit();
      } else {
        form.submit();
      }
    }

    function schedule() {
      if (timer) clearTimeout(timer);
      timer = setTimeout(submitNow, AUTO_DELAY);
    }

    function relevant(el) {
      if (!el || !el.name || el.disabled) return false;
      var tag = el.tagName;
      if (tag === 'SELECT' || tag === 'TEXTAREA') return true;
      if (tag !== 'INPUT') return false;
      var type = (el.type || 'text').toLowerCase();
      return ['text', 'search', 'number', 'date', 'time', 'tel', 'url', 'email']
        .indexOf(type) !== -1;
    }

    Array.prototype.forEach.call(form.elements, function (el) {
      if (!relevant(el)) return;
      var type = (el.type || 'text').toLowerCase();
      if (el.tagName === 'SELECT' || type === 'date' || type === 'time') {
        el.addEventListener('change', submitNow);
        return;
      }
      el.addEventListener('input', function (event) {
        if (event && event.isComposing) return; /* Persian IME composition */
        schedule();
      });
      el.addEventListener('change', submitNow);
      el.addEventListener('compositionend', schedule);
    });

    window.addEventListener('pageshow', function () { submitting = false; });
  }

  function initAutoForms() {
    Array.prototype.forEach.call(
      document.querySelectorAll('form.filter-note, form[data-auto-filter]'),
      setupAutoForm
    );
    restoreFocus();
  }

  /* Server-side filter forms: clear every column filter and re-submit while
     keeping period/sort parameters (hidden inputs stay untouched). */
  document.addEventListener('click', function (event) {
    var btn = event.target.closest('[data-clear-filters]');
    if (!btn) return;
    var form = btn.form || (btn.getAttribute('data-form')
      ? document.getElementById(btn.getAttribute('data-form'))
      : null);
    if (!form) return;
    event.preventDefault();
    Array.prototype.forEach.call(form.elements, function (el) {
      if (!el.name) return;
      if (el.name.indexOf('f_') === 0 || el.name.indexOf('pv_') === 0) {
        el.value = '';
      }
    });
    form.submit();
  });

  function initAllForms() {
    initAll();
    initAutoForms();
  }

  document.addEventListener('DOMContentLoaded', initAllForms);
  if (window.htmx) {
    document.addEventListener('htmx:afterSwap', initAllForms);
  }
})();
