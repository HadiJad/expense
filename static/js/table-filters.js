/* Client-side filter rows for small/config tables that are not GET lists.
   Server-side list pages use ordinary GET forms; this script only touches
   tables explicitly marked with data-client-filter. */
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

  document.addEventListener('DOMContentLoaded', initAll);
  if (window.htmx) {
    document.addEventListener('htmx:afterSwap', initAll);
  }
})();
