// neato-joystick-card — analog 2-axis thumb stick for the Neato drive engine.
// Writes number.<throttle> (forward +/back -) and number.<steer> (right +/left -)
// continuously while held, and 0/0 on release. Pairs with the ESP deadman.
class NeatoJoystickCard extends HTMLElement {
  setConfig(config) {
    if (!config.throttle_entity || !config.steer_entity) {
      throw new Error("neato-joystick-card: throttle_entity and steer_entity are required");
    }
    this._config = config;
    this._tx = 0; this._ty = 0;       // current normalised output (-1..1)
    this._active = false;
    if (!this._built) this._build();
  }

  _build() {
    this._built = true;
    const title = (this._config && this._config.title) || "Drive";
    this.innerHTML = `
      <ha-card header="${title}">
        <div class="njc-wrap" style="padding:16px;display:flex;flex-direction:column;align-items:center;gap:8px;">
          <div class="njc-label" style="font-size:12px;opacity:.6;">forward</div>
          <div class="njc-pad" style="position:relative;width:220px;height:220px;border-radius:50%;
               background:var(--secondary-background-color);border:2px solid var(--divider-color);
               touch-action:none;user-select:none;">
            <div class="njc-cross-v" style="position:absolute;left:50%;top:8%;bottom:8%;width:1px;background:var(--divider-color);"></div>
            <div class="njc-cross-h" style="position:absolute;top:50%;left:8%;right:8%;height:1px;background:var(--divider-color);"></div>
            <div class="njc-knob" style="position:absolute;width:72px;height:72px;border-radius:50%;
                 left:74px;top:74px;background:var(--primary-color);box-shadow:0 2px 6px rgba(0,0,0,.4);
                 transition:left .05s linear,top .05s linear;"></div>
          </div>
          <div class="njc-readout" style="font-size:12px;opacity:.6;font-variant-numeric:tabular-nums;">centered</div>
          <div class="njc-sub" style="font-size:11px;opacity:.45;">hold &amp; drag · release to stop</div>
        </div>
      </ha-card>`;
    this._pad = this.querySelector(".njc-pad");
    this._knob = this.querySelector(".njc-knob");
    this._readout = this.querySelector(".njc-readout");
    const pad = this._pad;
    pad.addEventListener("pointerdown", (e) => this._down(e));
    pad.addEventListener("pointermove", (e) => this._move(e));
    pad.addEventListener("pointerup", (e) => this._up(e));
    pad.addEventListener("pointercancel", (e) => this._up(e));
    pad.addEventListener("pointerleave", (e) => { if (this._active) this._up(e); });
    // Re-send the held position ~7x/s so the robot's deadman keeps her moving.
    this._timer = setInterval(() => { if (this._active) this._send(); }, 150);
    this._centerKnob();
  }

  _rect() { return this._pad.getBoundingClientRect(); }

  _down(e) {
    this._active = true;
    try { this._pad.setPointerCapture(e.pointerId); } catch (err) {}
    this._move(e);
  }

  _move(e) {
    if (!this._active) return;
    const r = this._rect();
    const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    const rad = r.width / 2;
    let dx = (e.clientX - cx) / rad;      // -1..1 right+
    let dy = (e.clientY - cy) / rad;      // -1..1 down+
    const m = Math.hypot(dx, dy);
    if (m > 1) { dx /= m; dy /= m; }      // clamp to the circle
    this._tx = dx;                        // steer: right +
    this._ty = -dy;                       // throttle: up (screen -) = forward +
    this._knob.style.transition = "none";
    this._knob.style.left = (74 + dx * 74) + "px";
    this._knob.style.top = (74 + dy * 74) + "px";
    this._send();
  }

  _up(e) {
    this._active = false;
    try { this._pad.releasePointerCapture(e.pointerId); } catch (err) {}
    this._tx = 0; this._ty = 0;
    this._centerKnob();
    this._send();                         // explicit stop
  }

  _centerKnob() {
    this._knob.style.transition = "left .08s linear,top .08s linear";
    this._knob.style.left = "74px";
    this._knob.style.top = "74px";
  }

  _send() {
    if (!this._hass) return;
    const thr = Math.round(this._ty * 100);
    const str = Math.round(this._tx * 100);
    if (this._readout) {
      this._readout.textContent = (thr === 0 && str === 0)
        ? "centered"
        : `throttle ${thr >= 0 ? "+" : ""}${thr} · steer ${str >= 0 ? "+" : ""}${str}`;
    }
    // Only call a service when the integer value actually changes, except the
    // interval tick which re-sends to refresh the deadman.
    if (this._lastThr !== thr) {
      this._hass.callService("number", "set_value",
        { entity_id: this._config.throttle_entity, value: thr });
      this._lastThr = thr;
    } else if (this._active) {
      this._hass.callService("number", "set_value",
        { entity_id: this._config.throttle_entity, value: thr });
    }
    if (this._lastStr !== str) {
      this._hass.callService("number", "set_value",
        { entity_id: this._config.steer_entity, value: str });
      this._lastStr = str;
    } else if (this._active) {
      this._hass.callService("number", "set_value",
        { entity_id: this._config.steer_entity, value: str });
    }
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) { this._lastThr = null; this._lastStr = null; this._send(); } // centre on load
  }

  getCardSize() { return 5; }
  disconnectedCallback() { if (this._timer) clearInterval(this._timer); }
}
customElements.define("neato-joystick-card", NeatoJoystickCard);
window.customCards = window.customCards || [];
window.customCards.push({ type: "neato-joystick-card", name: "Neato Joystick", description: "Analog thumb stick for the Neato drive engine" });
