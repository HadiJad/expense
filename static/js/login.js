/* login.js - password visibility, Caps Lock hint and submit state.
   All user-facing labels come from data-* attributes rendered by the
   template, so they follow the selected language. */
(function () {
  'use strict';

  var toggle = document.getElementById('password-toggle');
  var input = null;

  if (toggle) {
    var inputId = toggle.getAttribute('aria-controls');
    input = inputId ? document.getElementById(inputId) : null;

    if (input) {
      var sync = function () {
        var visible = input.type === 'text';
        toggle.setAttribute('aria-pressed', visible ? 'true' : 'false');
        var label = toggle.getAttribute(visible ? 'data-hide-label' : 'data-show-label');
        if (label) {
          toggle.setAttribute('aria-label', label);
          toggle.setAttribute('title', label);
        }
      };

      toggle.addEventListener('click', function () {
        input.type = input.type === 'password' ? 'text' : 'password';
        sync();
        input.focus({ preventScroll: true });
        try {
          var end = input.value.length;
          input.setSelectionRange(end, end);
        } catch (e) { /* unsupported input type */ }
      });
    }
  }

  var password = document.getElementById('id_password');
  var caps = document.getElementById('caps-hint');
  if (password && caps) {
    var updateCaps = function (event) {
      if (!event.getModifierState) return;
      caps.hidden = !event.getModifierState('CapsLock');
    };
    password.addEventListener('keydown', updateCaps);
    password.addEventListener('keyup', updateCaps);
    password.addEventListener('blur', function () { caps.hidden = true; });
  }

  var form = document.querySelector('form.auth-card');
  if (form) {
    form.addEventListener('submit', function () {
      var btn = form.querySelector('.auth-submit');
      if (!btn) return;
      btn.disabled = true;
      btn.setAttribute('aria-busy', 'true');
    });
  }
})();
