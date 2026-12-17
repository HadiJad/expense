/* profile_menu.js - header profile dropdown (vanilla, no dependencies).
 * The dropdown is fixed-positioned from JS so it is never clipped by the
 * horizontally scrollable app bar. Closes on outside click, Escape or scroll.
 */
(function () {
  "use strict";

  var toggle = document.getElementById("profile-menu-toggle");
  var menu = document.getElementById("profile-menu");
  if (!toggle || !menu) return;

  function isOpen() {
    return !menu.hidden;
  }

  function position() {
    menu.hidden = false;
    var rect = toggle.getBoundingClientRect();
    var width = menu.offsetWidth;
    var height = menu.offsetHeight;
    var left = rect.right - width;
    if (left < 8) left = Math.min(rect.left, window.innerWidth - width - 8);
    left = Math.max(8, left);
    var top = rect.bottom + 6;
    if (top + height > window.innerHeight - 8) {
      top = Math.max(8, rect.top - height - 6);
    }
    menu.style.left = left + "px";
    menu.style.top = top + "px";
  }

  function openMenu() {
    menu.hidden = false;
    position();
    toggle.setAttribute("aria-expanded", "true");
  }

  function closeMenu() {
    if (!isOpen()) return;
    menu.hidden = true;
    toggle.setAttribute("aria-expanded", "false");
  }

  toggle.addEventListener("click", function (event) {
    event.stopPropagation();
    if (isOpen()) closeMenu();
    else openMenu();
  });

  document.addEventListener("click", function (event) {
    if (!isOpen()) return;
    if (menu.contains(event.target) || toggle.contains(event.target)) return;
    closeMenu();
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && isOpen()) {
      closeMenu();
      toggle.focus();
    }
  });

  window.addEventListener("resize", function () {
    if (isOpen()) position();
  });
  window.addEventListener("scroll", closeMenu, true);
})();
