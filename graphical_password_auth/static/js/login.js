/* Graphical login page: collects clicks WITHOUT drawing markers (to resist
   shoulder-surfing) and sends them to the server for verification. */
(function () {
  "use strict";
  const { GraphicalCanvas, renderProgress, postJSON, showAlert } = window.GraphiPass;
  const config = JSON.parse(document.getElementById("login-config").textContent);
  const total = config.maxPoints;

  const els = {
    canvas: document.getElementById("gp-canvas"),
    progress: document.getElementById("gp-progress"),
    counter: document.getElementById("gp-counter"),
    undo: document.getElementById("btn-undo"),
    reset: document.getElementById("btn-reset"),
    submit: document.getElementById("btn-submit"),
    alert: document.getElementById("gp-alert"),
  };
  let startedAt = null;   // used to measure authentication completion time
  let busy = false;

  const widget = new GraphicalCanvas(els.canvas, {
    imageUrl: config.image.url,
    maxPoints: total,
    showMarkers: false,
    onReady: () => { startedAt = performance.now(); update(); els.canvas.focus({ preventScroll: true }); },
    onChange: update,
  });

  function update() {
    const count = widget.getPoints().length;
    renderProgress(els.progress, count, total);
    els.counter.textContent = `${count} / ${total}`;
    els.undo.disabled = count === 0 || busy;
    els.reset.disabled = count === 0 || busy;
    els.submit.disabled = !widget.isComplete() || busy;
  }

  async function submit() {
    if (busy || !widget.isComplete()) {return;}
    busy = true;
    widget.setEnabled(false);
    update();
    els.submit.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Verifying…';
    const duration = startedAt ? Math.round(performance.now() - startedAt) : null;
    const result = await postJSON(config.verifyUrl, {
      image_id: config.image.id,
      points: widget.getPoints(),
      duration_ms: duration,
    });
    if (result.success) {
      showAlert(els.alert, "success", "Verified! Signing you in…");
      window.location.assign(result.redirect);
      return;
    }
    busy = false;
    els.submit.innerHTML = '<i class="bi bi-box-arrow-in-right"></i> Sign in';
    widget.flash("shake");
    widget.reset();
    startedAt = performance.now();
    if (result.redirect) { setTimeout(() => window.location.assign(result.redirect), 1800); }
    if (result.locked) {
      showAlert(els.alert, "warning", result.message);
      widget.setEnabled(false);
      update();
      els.submit.disabled = true;
      return;
    }
    widget.setEnabled(true);
    showAlert(els.alert, "danger", result.message || "Authentication failed.");
    update();
  }

  els.undo.addEventListener("click", () => widget.undo());
  els.reset.addEventListener("click", () => widget.reset());
  els.submit.addEventListener("click", submit);
})();
