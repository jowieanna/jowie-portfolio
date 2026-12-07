/* Jowie 2.0 homepage interactions */
(() => {
  const hero = document.querySelector(".hero-editorial");
  if (hero) {
    let awakened = false;
    const wake = () => {
      if (awakened) return;
      awakened = true;
      hero.classList.add("is-awake");
      hero.removeEventListener("pointermove", wake);
      hero.removeEventListener("touchstart", wake);
      hero.removeEventListener("focusin", wake);
    };
    hero.addEventListener("pointermove", wake, { passive: true });
    hero.addEventListener("touchstart", wake, { passive: true, once: true });
    hero.addEventListener("focusin", wake, { once: true });
    window.setTimeout(() => hero.classList.add("is-awake"), 1600);
  }

  const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (finePointer && !reducedMotion) {
    const cursor = document.createElement("div");
    cursor.className = "soft-cursor";
    cursor.setAttribute("aria-hidden", "true");
    document.body.appendChild(cursor);
    let x = -100, y = -100, raf = 0;
    const move = (event) => {
      x = event.clientX; y = event.clientY;
      if (!raf) raf = requestAnimationFrame(() => {
        cursor.style.transform = `translate3d(${x}px,${y}px,0) translate(-50%,-50%)`;
        cursor.classList.add("is-visible");
        document.body.classList.add("has-soft-cursor");
        raf = 0;
      });
    };
    document.addEventListener("pointermove", move, { passive: true });
    const labelFor = (el) => {
      if (el.matches("[data-cursor='view']")) return "VIEW";
      if (el.matches("[data-cursor='explore']")) return "EXPLORE";
      if (el.matches("[data-cursor='external']")) return "↗";
      if (el.matches("a,button,[role='button']")) return "OPEN";
      return "";
    };
    document.querySelectorAll("a,button,[role='button'],[data-cursor]").forEach((el) => {
      el.addEventListener("pointerenter", () => {
        const label = labelFor(el);
        if (!label) return;
        cursor.dataset.label = label;
        cursor.classList.add("is-hovering");
      });
      el.addEventListener("pointerleave", () => {
        cursor.dataset.label = "";
        cursor.classList.remove("is-hovering");
      });
    });
    document.addEventListener("pointerdown", () => cursor.classList.add("is-pressed"), { passive: true });
    document.addEventListener("pointerup", () => cursor.classList.remove("is-pressed"), { passive: true });
    document.addEventListener("pointerleave", () => cursor.classList.remove("is-visible"));
  }

  const copyButton = document.querySelector("[data-copy-email].contact-copy-action");
  if (copyButton) {
    copyButton.addEventListener("click", () => {
      window.setTimeout(() => {
        if (copyButton.textContent.trim().toLowerCase() === "email copied") {
          copyButton.classList.add("is-copied");
        }
      }, 80);
    });
  }
})();
