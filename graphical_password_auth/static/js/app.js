/* Site-wide behaviour:
   1. confirmation dialogs for dangerous admin actions,
   2. toast notifications for Django messages,
   3. scroll-reveal animations and animated statistic counters,
   4. navbar shadow once the page is scrolled. */
(function () {
  "use strict";

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* 1. Confirmation dialog ------------------------------------------------ */
  function setUpConfirmDialog() {
    const modalEl = document.getElementById("confirmModal");
    if (!modalEl || !window.bootstrap) {
      return;
    }
    const modal = new window.bootstrap.Modal(modalEl);
    let pendingForm = null;

    document.addEventListener("submit", (event) => {
      const form = event.target;
      if (!form.matches("form[data-confirm]") || form.dataset.confirmed === "yes") {
        return;
      }
      event.preventDefault();
      pendingForm = form;
      modalEl.querySelector(".modal-title").textContent = form.dataset.confirmTitle || "Please confirm";
      modalEl.querySelector(".modal-body p").textContent = form.dataset.confirm;
      const okButton = modalEl.querySelector("[data-confirm-ok]");
      okButton.className = "btn " + (form.dataset.confirmButton || "btn-primary");
      okButton.textContent = form.dataset.confirmLabel || "Confirm";
      modal.show();
    });

    modalEl.querySelector("[data-confirm-ok]").addEventListener("click", () => {
      if (!pendingForm) {
        return;
      }
      pendingForm.dataset.confirmed = "yes";
      modal.hide();
      if (pendingForm.requestSubmit) {
        pendingForm.requestSubmit();
      } else {
        pendingForm.submit();
      }
    });
  }

  /* 2. Toasts: hidden (not removed) so the text stays in the page source. */
  function setUpToasts() {
    document.querySelectorAll("[data-toast]").forEach((toast, index) => {
      const isError = toast.classList.contains("tone-error");
      const duration = isError ? 10000 : 7000;
      toast.style.setProperty("--toast-duration", duration + "ms");
      toast.style.animationDelay = index * 90 + "ms";
      const hide = () => toast.classList.add("is-hiding");
      const timer = window.setTimeout(hide, duration);
      toast.querySelector("[data-toast-close]").addEventListener("click", () => {
        window.clearTimeout(timer);
        hide();
      });
    });
  }

  /* 3a. Scroll reveal: cards and section headings fade up as they appear. */
  function setUpReveal() {
    const selector = "main .gp-card:not(.no-reveal), main .reveal, main .section-title, main .cta-band";
    const targets = Array.from(document.querySelectorAll(selector)).filter(
      // The click-point canvas is never animated, so click positions stay exact.
      (el) => !el.closest(".hero, .page-header, .auth-card") && !el.querySelector(".gp-canvas")
    );
    if (reduceMotion || !("IntersectionObserver" in window)) {
      return;
    }
    targets.forEach((el) => {
      // Cards in the same grid row appear one after another (a short stagger).
      const column = el.parentElement;
      const row = column ? column.parentElement : null;
      const position = row ? Array.from(row.children).indexOf(column) : 0;
      el.style.setProperty("--reveal-delay", Math.min(Math.max(position, 0), 5) * 70 + "ms");
      el.setAttribute("data-reveal", "");
    });
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { rootMargin: "0px 0px -40px 0px", threshold: 0.05 }
    );
    targets.forEach((el) => observer.observe(el));
  }

  /* 3b. Count numeric statistics up from zero (values come from the server). */
  function setUpCounters() {
    if (reduceMotion) {
      return;
    }
    document.querySelectorAll("[data-count]").forEach((el) => {
      const text = el.textContent.trim();
      const match = text.match(/^(\d+(?:\.\d+)?)(.*)$/);
      if (!match) {
        return;
      }
      const target = parseFloat(match[1]);
      const decimals = (match[1].split(".")[1] || "").length;
      const suffix = match[2];
      const start = performance.now();
      const duration = 900;
      const step = (now) => {
        const progress = Math.min(1, (now - start) / duration);
        const eased = 1 - Math.pow(1 - progress, 3);
        el.textContent = (target * eased).toFixed(decimals) + suffix;
        if (progress < 1) {
          window.requestAnimationFrame(step);
        } else {
          el.textContent = text;
        }
      };
      window.requestAnimationFrame(step);
    });
  }

  /* 4. Navbar gets a stronger background once the page scrolls. */
  function setUpNavbar() {
    const navbar = document.querySelector("[data-navbar]");
    if (!navbar) {
      return;
    }
    const update = () => navbar.classList.toggle("is-scrolled", window.scrollY > 8);
    update();
    window.addEventListener("scroll", update, { passive: true });
  }

  setUpConfirmDialog();
  setUpToasts();
  setUpReveal();
  setUpCounters();
  setUpNavbar();
})();
