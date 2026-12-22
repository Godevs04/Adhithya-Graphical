/* =====================================================================
   GraphicalCanvas – reusable click-point selector (HTML5 Canvas API)

   How coordinates work:
   * The canvas is drawn with exactly the same aspect ratio as the image,
     so the canvas area == the visible image content (no empty borders).
   * A click is converted to NORMALISED coordinates:
         x = (clickX - canvasLeft) / canvasDisplayedWidth    -> 0 … 1
         y = (clickY - canvasTop)  / canvasDisplayedHeight   -> 0 … 1
     The same spot on the picture therefore gives the same numbers on a
     phone, a laptop or a large monitor.
   * Keyboard alternative: arrow keys move a cross-hair (Shift = bigger
     steps), Enter/Space selects, Backspace undoes the last point.
   ===================================================================== */
(function () {
  "use strict";

  class GraphicalCanvas {
    /**
     * @param {HTMLCanvasElement} canvas
     * @param {Object} options
     *   imageUrl, maxPoints, showMarkers (bool), tolerancePercent (number|null),
     *   onChange(points), onReady()
     */
    constructor(canvas, options) {
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d");
      this.options = Object.assign({ maxPoints: 5, showMarkers: true, tolerancePercent: null }, options);
      this.points = [];
      this.image = new Image();
      this.ready = false;
      this.cursor = null;        // keyboard cross-hair position (normalised)
      this.enabled = true;

      this._onResize = this._debounce(() => this._resize(), 120);
      this.image.onload = () => {
        this.ready = true;
        this._resize();
        window.addEventListener("resize", this._onResize);
        if (this.options.onReady) {this.options.onReady();}
      };
      this.image.onerror = () => {
        const wrap = this.canvas.closest(".gp-canvas-shell");
        if (wrap) {wrap.querySelector(".gp-loading").textContent = "The image could not be loaded.";}
      };
      this.image.src = this.options.imageUrl;

      canvas.addEventListener("pointerdown", (event) => this._handlePointer(event));
      canvas.addEventListener("keydown", (event) => this._handleKey(event));
      canvas.addEventListener("blur", () => { this.cursor = null; this.draw(); });
      canvas.addEventListener("contextmenu", (event) => event.preventDefault());
    }

    /* ---------- public API ---------- */
    getPoints() { return this.points.map((p) => ({ x: p.x, y: p.y })); }
    isComplete() { return this.points.length === this.options.maxPoints; }
    setShowMarkers(show) { this.options.showMarkers = show; this.draw(); }
    setEnabled(enabled) { this.enabled = enabled; this.canvas.setAttribute("aria-disabled", String(!enabled)); }

    undo() {
      if (!this.points.length) {return;}
      this.points.pop();
      this._changed();
    }

    reset() {
      this.points = [];
      this._changed();
    }

    flash(className) {
      this.canvas.classList.remove(className);
      void this.canvas.offsetWidth; // restart CSS animation
      this.canvas.classList.add(className);
    }

    /* ---------- sizing ---------- */
    _resize() {
      if (!this.ready) {return;}
      const wrap = this.canvas.parentElement;
      const ratio = this.image.naturalWidth / this.image.naturalHeight;
      // Keep tall images inside the viewport: limit the width so height <= 70vh.
      const maxHeight = Math.max(260, window.innerHeight * 0.7);
      wrap.style.maxWidth = Math.floor(maxHeight * ratio) + "px";
      const cssWidth = wrap.clientWidth;
      const cssHeight = cssWidth / ratio;
      const dpr = window.devicePixelRatio || 1;
      this.canvas.width = Math.round(cssWidth * dpr);
      this.canvas.height = Math.round(cssHeight * dpr);
      this.canvas.style.width = cssWidth + "px";
      this.canvas.style.height = cssHeight + "px";
      this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const loading = this.canvas.closest(".gp-canvas-shell")?.querySelector(".gp-loading");
      if (loading) {loading.remove();}
      this.draw();
    }

    /* ---------- input ---------- */
    _normalise(clientX, clientY) {
      const rect = this.canvas.getBoundingClientRect();
      const x = (clientX - rect.left) / rect.width;
      const y = (clientY - rect.top) / rect.height;
      return { x, y };
    }

    _handlePointer(event) {
      if (!this.ready || !this.enabled) {return;}
      if (event.button !== undefined && event.button !== 0) {return;} // left click / touch only
      event.preventDefault();
      const point = this._normalise(event.clientX, event.clientY);
      this.cursor = null;
      this._addPoint(point);
    }

    _handleKey(event) {
      if (!this.ready || !this.enabled) {return;}
      const step = event.shiftKey ? 0.05 : 0.01;
      const moves = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step] };
      if (moves[event.key]) {
        event.preventDefault();
        if (!this.cursor) {this.cursor = { x: 0.5, y: 0.5 };}
        this.cursor.x = Math.min(1, Math.max(0, this.cursor.x + moves[event.key][0]));
        this.cursor.y = Math.min(1, Math.max(0, this.cursor.y + moves[event.key][1]));
        this.draw();
      } else if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        if (!this.cursor) { this.cursor = { x: 0.5, y: 0.5 }; this.draw(); return; }
        this._addPoint({ x: this.cursor.x, y: this.cursor.y });
      } else if (event.key === "Backspace") {
        event.preventDefault();
        this.undo();
      }
    }

    _addPoint(point) {
      // Reject anything outside the picture (e.g. on the rounded border).
      if (point.x < 0 || point.x > 1 || point.y < 0 || point.y > 1) {return;}
      if (this.isComplete()) { this.flash("shake"); return; }
      this.points.push({ x: +point.x.toFixed(5), y: +point.y.toFixed(5) });
      if (!this.options.showMarkers) {this.flash("flash");}
      this._changed();
    }

    _changed() {
      this.draw();
      if (this.options.onChange) {this.options.onChange(this.getPoints());}
    }

    /* ---------- drawing ---------- */
    draw() {
      if (!this.ready) {return;}
      const ctx = this.ctx;
      const w = parseFloat(this.canvas.style.width);
      const h = parseFloat(this.canvas.style.height);
      ctx.clearRect(0, 0, w, h);
      ctx.drawImage(this.image, 0, 0, w, h);

      if (this.options.showMarkers) {
        const toleranceRadius = this.options.tolerancePercent
          ? (this.options.tolerancePercent / 100) * Math.hypot(w, h)
          : null;
        // Lines show the order of the points.
        if (this.points.length > 1) {
          ctx.save();
          ctx.setLineDash([6, 6]);
          ctx.strokeStyle = "rgba(255,255,255,.85)";
          ctx.lineWidth = 2;
          ctx.beginPath();
          this.points.forEach((p, i) => (i ? ctx.lineTo(p.x * w, p.y * h) : ctx.moveTo(p.x * w, p.y * h)));
          ctx.stroke();
          ctx.restore();
        }
        this.points.forEach((p, i) => this._drawMarker(p.x * w, p.y * h, i + 1, toleranceRadius));
      }

      if (this.cursor) {this._drawCursor(this.cursor.x * w, this.cursor.y * h);}
    }

    _drawMarker(x, y, number, toleranceRadius) {
      const ctx = this.ctx;
      if (toleranceRadius) {
        ctx.beginPath();
        ctx.arc(x, y, toleranceRadius, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(37, 99, 235, .16)";
        ctx.fill();
        ctx.setLineDash([4, 4]);
        ctx.strokeStyle = "rgba(147, 197, 253, .9)";
        ctx.lineWidth = 1.5;
        ctx.stroke();
        ctx.setLineDash([]);
      }
      ctx.beginPath();
      ctx.arc(x, y, 15, 0, Math.PI * 2);
      ctx.fillStyle = "#2563eb";
      ctx.shadowColor = "rgba(0,0,0,.45)";
      ctx.shadowBlur = 8;
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.lineWidth = 3;
      ctx.strokeStyle = "#ffffff";
      ctx.stroke();
      ctx.fillStyle = "#ffffff";
      ctx.font = "700 14px Inter, system-ui, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(String(number), x, y + 1);
    }

    _drawCursor(x, y) {
      const ctx = this.ctx;
      ctx.save();
      ctx.strokeStyle = "#facc15";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(x, y, 12, 0, Math.PI * 2);
      ctx.moveTo(x - 20, y); ctx.lineTo(x - 6, y);
      ctx.moveTo(x + 6, y); ctx.lineTo(x + 20, y);
      ctx.moveTo(x, y - 20); ctx.lineTo(x, y - 6);
      ctx.moveTo(x, y + 6); ctx.lineTo(x, y + 20);
      ctx.stroke();
      ctx.restore();
    }

    _debounce(fn, wait) {
      let timer;
      return () => { clearTimeout(timer); timer = setTimeout(fn, wait); };
    }
  }

  /* ---------- small shared helpers ---------- */
  function renderProgress(container, count, total) {
    if (!container) {return;}
    if (container.children.length !== total) {
      container.innerHTML = "";
      for (let i = 0; i < total; i++) {
        const dot = document.createElement("span");
        dot.className = "dot";
        container.appendChild(dot);
      }
    }
    Array.from(container.children).forEach((dot, i) => dot.classList.toggle("filled", i < count));
  }

  function csrfToken() {
    const input = document.querySelector("input[name=csrfmiddlewaretoken]");
    return input ? input.value : "";
  }

  async function postJSON(url, payload) {
    const response = await fetch(url, {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken(), "X-Requested-With": "XMLHttpRequest" },
      body: JSON.stringify(payload),
    });
    let data;
    try {
      data = await response.json();
    } catch {
      // The server did not return JSON (for example an HTML error page).
      data = { success: false, message: "Unexpected server response." };
    }
    data.status = response.status;
    return data;
  }

  function showAlert(element, type, message) {
    if (!element) {return;}
    element.className = `alert alert-${type} d-flex align-items-start gap-2`;
    element.innerHTML = "";
    const icon = document.createElement("i");
    icon.className = { danger: "bi bi-x-octagon-fill", warning: "bi bi-lock-fill", success: "bi bi-check-circle-fill", info: "bi bi-info-circle-fill" }[type] || "bi bi-info-circle";
    const text = document.createElement("div");
    text.textContent = message; // textContent: never inject HTML from the server
    element.append(icon, text);
    element.hidden = false;
  }

  window.GraphiPass = { GraphicalCanvas, renderProgress, postJSON, showAlert };
})();
