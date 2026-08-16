document.addEventListener("DOMContentLoaded", function () {
  // Mobile nav toggle
  var toggle = document.getElementById("navToggle");
  var menu = document.getElementById("navMenu");
  if (toggle && menu) {
    toggle.addEventListener("click", function () {
      var isOpen = menu.classList.toggle("open");
      toggle.setAttribute("aria-expanded", isOpen ? "true" : "false");
    });
  }

  // Mobile dropdown toggle (categories)
  document.querySelectorAll(".nav-dropdown-toggle").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (window.innerWidth <= 720) {
        btn.parentElement.classList.toggle("open");
      }
    });
  });

  // Dismiss flash messages
  document.querySelectorAll(".alert-close").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var alertEl = btn.closest(".alert");
      if (alertEl) {
        alertEl.style.opacity = "0";
        setTimeout(function () { alertEl.remove(); }, 200);
      }
    });
  });

  // Auto-dismiss messages after a while
  setTimeout(function () {
    document.querySelectorAll(".alert").forEach(function (alertEl) {
      alertEl.style.transition = "opacity .4s ease";
      alertEl.style.opacity = "0";
      setTimeout(function () { alertEl.remove(); }, 400);
    });
  }, 6000);

  // Confirm destructive actions that aren't already on a dedicated confirm page
  document.querySelectorAll("[data-confirm]").forEach(function (el) {
    el.addEventListener("submit", function (e) {
      if (!window.confirm(el.getAttribute("data-confirm"))) {
        e.preventDefault();
      }
    });
  });
});
