/* Enrollment page: choose points (markers visible), then confirm them
   by clicking again with markers hidden – like typing a password twice. */
(function () {
  "use strict";
  const { GraphicalCanvas, renderProgress, postJSON, showAlert } = window.GraphiPass;
  const config = JSON.parse(document.getElementById("enroll-config").textContent);
  const total = config.maxPoints;

  const els = {
    canvas: document.getElementById("gp-canvas"),
    progress: document.getElementById("gp-progress"),
    counter: document.getElementById("gp-counter"),
    phaseLabel: document.getElementById("gp-phase"),
    instructions: document.getElementById("gp-instructions"),
    undo: document.getElementById("btn-undo"),
    reset: document.getElementById("btn-reset"),
    next: document.getElementById("btn-next"),
    save: document.getElementById("btn-save"),
    restart: document.getElementById("btn-restart"),
    alert: document.getElementById("gp-alert"),
    toggle: document.getElementById("toggle-markers"),
  };

  let phase = "create";       // "create" -> "confirm"
  let chosenPoints = [];

  const widget = new GraphicalCanvas(els.canvas, {
    imageUrl: config.image.url,
    maxPoints: total,
    showMarkers: true,
    tolerancePercent: config.tolerancePercent,
    onChange: update,
    onReady: update,
  });

  function update() {
    const count = widget.getPoints().length;
    renderProgress(els.progress, count, total);
    els.counter.textContent = `${count} / ${total} points selected`;
    els.undo.disabled = count === 0;
    els.reset.disabled = count === 0;
    els.next.disabled = !(phase === "create" && widget.isComplete());
    els.save.disabled = !(phase === "confirm" && widget.isComplete());
  }

  function setPhase(newPhase) {
    phase = newPhase;
    const confirming = phase === "confirm";
    els.phaseLabel.className = "phase-pill " + (confirming ? "tone-amber" : "tone-blue");
    els.phaseLabel.innerHTML = confirming
      ? '<i class="bi bi-shield-check"></i> Step 2 of 2 · Confirm'
      : '<i class="bi bi-hand-index-thumb"></i> Step 1 of 2 · Create';
    els.instructions.textContent = confirming
      ? `Now click the same ${total} points again, in the same order. Markers are hidden to check that you remember them.`
      : `Click ${total} memorable points on the picture. The order matters. Avoid obvious spots and keep points apart.`;
    els.next.hidden = confirming;
    els.save.hidden = !confirming;
    els.restart.hidden = !confirming;
    if (els.toggle) {els.toggle.closest(".form-check").hidden = !confirming;}
    widget.setShowMarkers(!confirming);
    widget.reset();
    els.alert.hidden = true;
    els.canvas.focus({ preventScroll: true });
  }

  els.undo.addEventListener("click", () => widget.undo());
  els.reset.addEventListener("click", () => widget.reset());
  els.next.addEventListener("click", () => {
    chosenPoints = widget.getPoints();
    setPhase("confirm");
  });
  els.restart.addEventListener("click", () => { chosenPoints = []; setPhase("create"); });
  if (els.toggle) {
    els.toggle.addEventListener("change", () => widget.setShowMarkers(els.toggle.checked));
  }

  els.save.addEventListener("click", async () => {
    els.save.disabled = true;
    els.save.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Saving…';
    const result = await postJSON(config.saveUrl, {
      image_id: config.image.id,
      points: chosenPoints,
      confirmation_points: widget.getPoints(),
    });
    if (result.success) {
      showAlert(els.alert, "success", "Graphical password saved securely. Redirecting…");
      window.location.assign(result.redirect);
      return;
    }
    showAlert(els.alert, "danger", result.message || "Could not save your graphical password.");
    widget.flash("shake");
    els.save.innerHTML = '<i class="bi bi-check2-circle"></i> Save graphical password';
    if (result.status === 403) { setTimeout(() => window.location.reload(), 2500); return; }
    // Points too close or confirmation mismatch: start again from step 1.
    chosenPoints = [];
    setTimeout(() => { setPhase("create"); showAlert(els.alert, "danger", result.message); }, 50);
  });

  setPhase("create");
})();
