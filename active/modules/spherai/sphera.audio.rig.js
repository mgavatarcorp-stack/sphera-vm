(function (global) {
  "use strict";

  const clamp = (value, min, max) => Math.max(min, Math.min(max, value));
  const STATE_SOUND = {
    blind: { notes: [196, 246.94, 293.66], color: 0.72 },
    sighted: { notes: [220, 277.18, 329.63], color: 0.82 },
    resonant: { notes: [261.63, 329.63, 392], color: 0.92 },
    hatched: { notes: [293.66, 369.99, 440], color: 1 },
  };

  class SpheraAudioRig {
    constructor(options = {}) {
      this.masterVolume = clamp(Number(options.masterVolume ?? 0.18), 0, 1);
      this.context = null;
      this.master = null;
      this.limiter = null;
      this.buses = {};
      this.enabled = false;
      this.supported = true;
      this.lastFieldUpdate = 0;
      this.lastFieldNoteAt = 0;
      this.lastFieldSample = null;
      this.fieldNoteIndex = 0;
      this.lastFrogAt = 0;
      this.fieldState = "blind";
      this._visibilityHandler = () => this._applyVisibility();
      global.document?.addEventListener("visibilitychange", this._visibilityHandler);
    }

    _emit(type, detail = {}) {
      if (!global.document || !global.CustomEvent) return;
      global.document.dispatchEvent(new global.CustomEvent("sphera:audio", {
        detail: { type, ...detail, status: this.status() },
      }));
    }

    _ensureContext() {
      if (this.context) return true;

      const AudioContextCtor = global.AudioContext || global.webkitAudioContext;
      if (!AudioContextCtor) {
        this.supported = false;
        return false;
      }

      this.context = new AudioContextCtor();
      const ctx = this.context;

      this.master = ctx.createGain();
      this.master.gain.value = 0.0001;

      this.limiter = ctx.createDynamicsCompressor();
      this.limiter.threshold.value = -12;
      this.limiter.knee.value = 12;
      this.limiter.ratio.value = 8;
      this.limiter.attack.value = 0.004;
      this.limiter.release.value = 0.18;

      this.master.connect(this.limiter);
      this.limiter.connect(ctx.destination);

      this.buses.ambient = this._createBus(0.82);
      this.buses.event = this._createBus(0.78);
      this.buses.creature = this._createBus(0.58);
      return true;
    }

    _createBus(level) {
      const gain = this.context.createGain();
      gain.gain.value = level;
      gain.connect(this.master);
      return gain;
    }

    async start() {
      if (!this._ensureContext()) {
        this._emit("status", { enabled: false });
        return false;
      }
      if (this.context.state === "suspended") {
        await this.context.resume();
      }
      this.enabled = true;
      const now = this.context.currentTime;
      this.master.gain.cancelScheduledValues(now);
      this.master.gain.setTargetAtTime(this.masterVolume, now, 0.08);
      this.lastFieldSample = null;
      this.lastFieldNoteAt = 0;
      this._emit("status", { enabled: true });
      return true;
    }

    stop() {
      this.enabled = false;
      if (!this.context) {
        this._emit("status", { enabled: false });
        return;
      }
      const now = this.context.currentTime;
      this.master.gain.cancelScheduledValues(now);
      this.master.gain.setTargetAtTime(0.0001, now, 0.05);
      this.lastFieldSample = null;
      this._emit("status", { enabled: false });
    }

    async toggle(force) {
      const shouldEnable = typeof force === "boolean" ? force : !this.enabled;
      if (shouldEnable) return this.start();
      this.stop();
      return false;
    }

    setVolume(value) {
      this.masterVolume = clamp(Number(value), 0, 1);
      if (this.context && this.enabled) {
        this.master.gain.setTargetAtTime(this.masterVolume, this.context.currentTime, 0.05);
      }
      this._emit("volume", { volume: this.masterVolume });
    }

    _applyVisibility() {
      if (!this.context || !this.enabled) return;
      const target = global.document?.hidden ? 0.0001 : this.masterVolume;
      this.master.gain.setTargetAtTime(target, this.context.currentTime, 0.08);
    }

    updateField(snapshot = {}) {
      if (!this.context || !this.enabled) return;
      const nowMs = global.performance?.now?.() ?? Date.now();
      if (nowMs - this.lastFieldUpdate < 45) return;
      this.lastFieldUpdate = nowMs;

      const stateName = STATE_SOUND[snapshot.state] ? snapshot.state : "blind";
      const state = STATE_SOUND[stateName];
      const breath = clamp(Number(snapshot.breath) || 0, 0, 1);
      const rawResonance = Math.max(0, Number(snapshot.resonance) || 0);
      const resonance = clamp(Math.log1p(rawResonance) / Math.log1p(120), 0, 1);
      const operatorCount = Math.max(0, Number(snapshot.operatorCount) || 0);
      const motion = clamp((Number(snapshot.avgSpeed) || 0) / 4.8, 0, 1);
      const activity = clamp(
        resonance * 0.58 + motion * 0.28 + clamp(operatorCount / 6, 0, 1) * 0.14,
        0,
        1
      );
      const previous = this.lastFieldSample;

      this.fieldState = stateName;
      this.lastFieldSample = { state: stateName, breath, activity, operatorCount };
      if (!previous || operatorCount !== previous.operatorCount) {
        this._emit("status", { reason: "field-activity" });
      }

      // The field is deliberately quiet at rest. Existing action and state cues
      // carry the moment-to-moment feedback; these sparse sparkles only appear
      // once the user has woven an operator into the field.
      if (!previous || operatorCount === 0) return;
      if (stateName !== previous.state || operatorCount !== previous.operatorCount) return;

      const breathCrest = previous.breath < 0.84 && breath >= 0.84;
      const activityJump = activity - previous.activity >= 0.08;
      const cooldown = 1900 - activity * 700;
      if ((!breathCrest && !activityJump) || nowMs - this.lastFieldNoteAt < cooldown) return;

      this.lastFieldNoteAt = nowMs;
      const note = state.notes[this.fieldNoteIndex % state.notes.length];
      this.fieldNoteIndex += 1;
      const pan = Math.sin((Number(snapshot.tick) || this.fieldNoteIndex) * 0.031) * 0.58;
      const intensity = 0.42 + activity * 0.38;
      const gain = (0.014 + activity * 0.016) * state.color;

      this._tone({
        frequency: note * (1 + breath * 0.025),
        endFrequency: note * (1.04 + activity * 0.035),
        duration: 0.16 + activity * 0.1,
        type: this.fieldNoteIndex % 2 ? "sine" : "triangle",
        gain,
        pan,
        bus: "ambient",
      });

      if ((stateName === "resonant" || stateName === "hatched") && activity > 0.68) {
        this._tone({
          frequency: state.notes[(this.fieldNoteIndex + 1) % state.notes.length] * 2,
          duration: 0.12 + activity * 0.06,
          type: "sine",
          gain: gain * 0.48,
          pan: -pan * 0.72,
          delay: 0.055,
          bus: "ambient",
        });
      }

      this._emit("cue", { name: "field-sparkle", intensity, pan });
    }

    cue(name, options = {}) {
      if (!this.context || !this.enabled) return false;
      const intensity = clamp(Number(options.intensity ?? 0.7), 0.1, 1);
      const pan = clamp(Number(options.pan ?? 0), -1, 1);
      const eventGain = 0.08 * intensity;

      const cues = {
        online: [
          { frequency: 440, duration: 0.34, type: "sine", gain: eventGain },
          { frequency: 660, duration: 0.26, type: "triangle", gain: eventGain * 0.55, delay: 0.08 },
        ],
        checkpoint: [
          { frequency: 392, duration: 0.28, type: "triangle", gain: eventGain },
          { frequency: 588, duration: 0.22, type: "sine", gain: eventGain * 0.55, delay: 0.07 },
        ],
        return: [
          { frequency: 528, endFrequency: 396, duration: 0.36, type: "sine", gain: eventGain },
        ],
        spawn: [
          { frequency: 659.25, endFrequency: 440, duration: 0.42, type: "triangle", gain: eventGain },
        ],
        clear: [
          { frequency: 330, endFrequency: 132, duration: 0.3, type: "sine", gain: eventGain * 0.75 },
        ],
        reset: [
          { frequency: 264, endFrequency: 528, duration: 0.42, type: "sine", gain: eventGain * 0.72 },
        ],
        operator: [
          { frequency: Number(options.frequency) || 220, endFrequency: (Number(options.frequency) || 220) * 1.18, duration: 0.16, type: "triangle", gain: eventGain * 0.62 },
        ],
        error: [
          { frequency: 82.41, duration: 0.44, type: "sawtooth", gain: eventGain * 0.62 },
        ],
        sighted: [
          { frequency: 554.37, duration: 0.34, type: "sine", gain: eventGain },
          { frequency: 692.96, duration: 0.28, type: "triangle", gain: eventGain * 0.54, delay: 0.08 },
        ],
        resonant: [
          { frequency: 392, duration: 0.38, type: "triangle", gain: eventGain },
          { frequency: 588, duration: 0.34, type: "sine", gain: eventGain * 0.58, delay: 0.09 },
          { frequency: 784, duration: 0.28, type: "sine", gain: eventGain * 0.34, delay: 0.16 },
        ],
        hatched: [
          { frequency: 440, duration: 0.46, type: "triangle", gain: eventGain },
          { frequency: 659.25, duration: 0.4, type: "sine", gain: eventGain * 0.64, delay: 0.09 },
          { frequency: 880, duration: 0.34, type: "sine", gain: eventGain * 0.42, delay: 0.18 },
        ],
      };

      const pattern = cues[name];
      if (!pattern) return false;
      pattern.forEach((tone) => this._tone({ ...tone, pan }));
      this._emit("cue", { name, intensity, pan });
      return true;
    }

    operatorCue(type, xRatio = 0.5, intensity = 0.7) {
      const frequencies = {
        singularity_attract: 196,
        singularity_repulse: 246.94,
        vortex_cw: 293.66,
        vortex_ccw: 329.63,
        shear_x: 369.99,
        pulse: 440,
      };
      return this.cue("operator", {
        frequency: frequencies[type] || 220,
        pan: clamp(xRatio * 2 - 1, -1, 1),
        intensity,
      });
    }

    frog(options = {}) {
      if (!this.context || !this.enabled) return false;
      const nowMs = global.performance?.now?.() ?? Date.now();
      if (nowMs - this.lastFrogAt < 240) return false;
      this.lastFrogAt = nowMs;

      const ctx = this.context;
      const now = ctx.currentTime;
      const pan = clamp(Number(options.pan ?? 0), -1, 1);
      const intensity = clamp(Number(options.intensity ?? 0.5), 0.1, 1);
      const pitch = clamp(Number(options.pitch ?? 280), 90, 900);
      const oscillator = ctx.createOscillator();
      const filter = ctx.createBiquadFilter();
      const gain = ctx.createGain();
      const panner = ctx.createStereoPanner ? ctx.createStereoPanner() : null;

      oscillator.type = Math.random() > 0.5 ? "triangle" : "sawtooth";
      oscillator.frequency.setValueAtTime(pitch, now);
      oscillator.frequency.exponentialRampToValueAtTime(Math.max(70, pitch * 0.56), now + 0.14);
      filter.type = "bandpass";
      filter.frequency.value = pitch * 2.1;
      filter.Q.value = 1.8;
      gain.gain.setValueAtTime(0.0001, now);
      gain.gain.exponentialRampToValueAtTime(0.035 * intensity, now + 0.012);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.19);

      oscillator.connect(filter);
      filter.connect(gain);
      if (panner) {
        panner.pan.value = pan;
        gain.connect(panner);
        panner.connect(this.buses.creature);
      } else {
        gain.connect(this.buses.creature);
      }
      oscillator.start(now);
      oscillator.stop(now + 0.21);
      return true;
    }

    _tone({ frequency, endFrequency, duration = 0.2, type = "sine", gain = 0.05, attack = 0.012, pan = 0, delay = 0, bus = "event" }) {
      const ctx = this.context;
      const start = ctx.currentTime + delay;
      const oscillator = ctx.createOscillator();
      const envelope = ctx.createGain();
      const panner = ctx.createStereoPanner ? ctx.createStereoPanner() : null;

      oscillator.type = type;
      oscillator.frequency.setValueAtTime(Math.max(20, frequency), start);
      if (endFrequency) {
        oscillator.frequency.exponentialRampToValueAtTime(Math.max(20, endFrequency), start + duration * 0.82);
      }
      envelope.gain.setValueAtTime(0.0001, start);
      envelope.gain.exponentialRampToValueAtTime(Math.max(0.0002, gain), start + attack);
      envelope.gain.exponentialRampToValueAtTime(0.0001, start + duration);

      oscillator.connect(envelope);
      if (panner) {
        panner.pan.value = pan;
        envelope.connect(panner);
        panner.connect(this.buses[bus] || this.buses.event);
      } else {
        envelope.connect(this.buses[bus] || this.buses.event);
      }
      oscillator.start(start);
      oscillator.stop(start + duration + 0.02);
    }

    status() {
      return {
        supported: this.supported,
        enabled: this.enabled,
        contextState: this.context?.state || "uninitialized",
        fieldState: this.fieldState,
        activity: this.lastFieldSample?.activity || 0,
        operatorCount: this.lastFieldSample?.operatorCount || 0,
        volume: this.masterVolume,
      };
    }

    async destroy() {
      global.document?.removeEventListener("visibilitychange", this._visibilityHandler);
      if (!this.context) return;
      this.enabled = false;
      await this.context.close();
      this.context = null;
    }
  }

  global.SpheraAudioRig = SpheraAudioRig;
})(window);
