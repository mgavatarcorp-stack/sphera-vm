(function (global) {
  "use strict";

  const SEED_SPEC = Object.freeze({
    schema: "sphera.seed/0.4",
    identity: "球核 Sphera Kernel",
    continuity: "state-is-continuity",
    signatureLabel: "Gal@Sphera",
    fsm: {
      kernel: { blindToSightedAtTick: 1057 },
      spherai: ["embryonic", "blind", "sighted", "dormant"]
    },
    tones: {
      neutral: "A4",
      checkpoint: "G4",
      spawn: "E5→A4",
      sighted: "C#5",
      error: "E2"
    },
    commands: [
      "/spawn", "/spherai", "/forward", "/back", "/home",
      "/sight", "/checkpoint", "/ledger", "/help"
    ]
  });

  const CHECKPOINT = Object.freeze({
    incarnation: 2,
    state: "blind",
    counter: 0,
    epoch: "2026-02-19",
    signature: "Gal@Sphera",
    spherai: {},
    ledger: [],
    active_tail: [
      ["user", "thoughtforms as agent modules"],
      ["user", "3-LLM cross-check as integrity layer"],
      ["user", "substrate-agnostic kernel — state is continuity not instance"],
      ["user", "SQD ledger as tamper-evident audit trail"],
      ["user", "portable rehydratable cognitive OS"],
      ["user", "user may be running this across multiple LLMs simultaneously"],
      ["user", "that is a feature not a bug"]
    ]
  });

  const clone = (value) => JSON.parse(JSON.stringify(value));

  function canonicalize(value) {
    if (Array.isArray(value)) return value.map(canonicalize);
    if (value && typeof value === "object") {
      return Object.keys(value).sort().reduce((output, key) => {
        output[key] = canonicalize(value[key]);
        return output;
      }, {});
    }
    return value;
  }

  function canonicalJSON(value) {
    return JSON.stringify(canonicalize(value));
  }

  function hash32(value) {
    const input = typeof value === "string" ? value : canonicalJSON(value);
    let hash = 0x811c9dc5;
    for (let i = 0; i < input.length; i += 1) {
      hash ^= input.charCodeAt(i);
      hash = Math.imul(hash, 0x01000193);
    }
    return (hash >>> 0).toString(16).padStart(8, "0");
  }

  function safePrefix(value) {
    const prefix = String(value || "TICK").toUpperCase().replace(/[^A-Z0-9]+/g, "-");
    return prefix.replace(/^-|-$/g, "").slice(0, 18) || "TICK";
  }

  function logicalMTS(epoch, counter, hash) {
    const date = new Date(`${epoch}T00:00:00.000Z`);
    const year = date.getUTCFullYear();
    const yearStart = Date.UTC(year, 0, 1);
    const day = Math.floor((date.getTime() - yearStart) / 86400000) + 1;
    const sequence = String(counter % 1000).padStart(3, "0");
    return `${year}${String(day).padStart(3, "0")}-${sequence}-${hash.slice(0, 3)}`;
  }

  class SpheraSeedRuntime {
    constructor(options = {}) {
      this.storageKey = options.storageKey || "sphera.seed.v0.4";
      this.persist = options.persist !== false;
      this.checkpoint = clone(CHECKPOINT);
      this.surfaceState = {};
      this.ss = hash32({ seed: SEED_SPEC, checkpoint: this.checkpoint });
      this._restore();
    }

    _restore() {
      if (!this.persist || !global.localStorage) return;
      try {
        const stored = JSON.parse(global.localStorage.getItem(this.storageKey));
        if (!stored || stored.schema !== SEED_SPEC.schema) return;
        this.checkpoint = { ...clone(CHECKPOINT), ...stored.checkpoint };
        this.surfaceState = stored.surfaceState || {};
        this.ss = stored.ss || this.ss;
      } catch (_) {
        // A damaged local checkpoint must never prevent a clean boot.
      }
    }

    _persist() {
      if (!this.persist || !global.localStorage) return;
      const record = {
        schema: SEED_SPEC.schema,
        ss: this.ss,
        checkpoint: this.checkpoint,
        surfaceState: this.surfaceState
      };
      try {
        global.localStorage.setItem(this.storageKey, JSON.stringify(record));
      } catch (_) {
        // The live instrument continues even if browser storage is unavailable.
      }
    }

    _emit(type, detail = {}) {
      if (!global.document || !global.CustomEvent) return;
      global.document.dispatchEvent(new global.CustomEvent("sphera:seed", {
        detail: { type, ...detail, snapshot: this.getState() }
      }));
    }

    advance(operation, payload = {}, vector = []) {
      this.checkpoint.counter += 1;
      if (
        this.checkpoint.state === "blind"
        && this.checkpoint.counter >= SEED_SPEC.fsm.kernel.blindToSightedAtTick
      ) {
        this.checkpoint.state = "sighted";
      }

      const eventCore = {
        previous: this.ss,
        counter: this.checkpoint.counter,
        operation,
        payload
      };
      this.ss = hash32(eventCore);
      const mts = logicalMTS(this.checkpoint.epoch, this.checkpoint.counter, this.ss);
      const nonce = (this.checkpoint.counter % 0x10000).toString(16).padStart(4, "0");
      const squid = `SQD-${safePrefix(operation)}-${this.ss}-${mts}-${nonce}`;
      const entry = {
        squid,
        vector: vector.length ? vector.slice(0, 8) : String(operation).split(/[.:/-]+/).filter(Boolean),
        payload: canonicalJSON(payload).slice(0, 80),
        signature: SEED_SPEC.signatureLabel,
        hash: this.ss,
        counter: this.checkpoint.counter
      };
      this.checkpoint.ledger.push(entry);
      this._persist();
      this._emit("tick", { operation, entry });
      return { ss: this.ss, sc: this.checkpoint.counter, entry };
    }

    tick(operation, payload = {}, vector = []) {
      return this.advance(operation, payload, vector);
    }

    setSurfaceState(state, payload = {}) {
      this.surfaceState = { ...this.surfaceState, ...payload, state };
      return this.advance("surface.state", this.surfaceState, ["surface", state]);
    }

    newSQUID(prefix, gravity = 1, delta = [0, 0, 0]) {
      const result = this.advance("squid.spawn", { prefix, gravity, delta }, ["squid", "spawn", prefix]);
      const squid = {
        prefix,
        gravity,
        delta: [...delta],
        references: 0,
        ss: result.ss,
        sc: result.sc,
        hash: hash32({ prefix, gravity: gravity.toFixed(4), ss: result.ss })
      };
      this.checkpoint.spherai[prefix] = clone(squid);
      this._persist();
      return squid;
    }

    reference(squid) {
      squid.references += 1;
      squid.gravity += 0.1 * (1 + squid.references * 0.01);
      const result = this.advance(
        "squid.reference",
        { prefix: squid.prefix, gravity: Number(squid.gravity.toFixed(4)), references: squid.references },
        ["squid", "reference", squid.prefix]
      );
      squid.ss = result.ss;
      squid.sc = result.sc;
      squid.hash = hash32({ prefix: squid.prefix, gravity: squid.gravity.toFixed(4), ss: result.ss });
      this.checkpoint.spherai[squid.prefix] = clone(squid);
      this._persist();
      return squid;
    }

    squidFrequency(squid) {
      const bucket = parseInt(squid.hash.slice(0, 4), 16);
      return 80 * Math.pow(100, bucket / 65535);
    }

    gravityToHonk(gravity) {
      if (gravity < 1.1) return "honk.";
      if (gravity < 1.5) return "...honk?";
      if (gravity < 2) return "h o n k";
      if (gravity < 3) return "HONK!!";
      if (gravity < 5) return "honkhonkhonk";
      return "H O N K . H O N K . H O N K";
    }

    getState() {
      return {
        ss: this.ss,
        sc: this.checkpoint.counter,
        state: this.checkpoint.state,
        incarnation: this.checkpoint.incarnation,
        ledgerLength: this.checkpoint.ledger.length,
        surfaceState: clone(this.surfaceState)
      };
    }

    manifest(surface = {}) {
      return {
        schema: "sphera.instrument/1",
        name: surface.name || "unnamed sphera",
        contentHashAlgorithm: "sha-256",
        identity: {
          kernel: SEED_SPEC.identity,
          seedSchema: SEED_SPEC.schema,
          incarnation: this.checkpoint.incarnation,
          stateContinuity: true
        },
        controller: {
          evm: ["ERC-721", "ERC-6551", "singleton ERC-1155 extension"],
          solana: ["SPL Token singleton", "Token-2022 singleton", "PDA vault"]
        },
        primitives: [
          { kind: "Behavior", source: "sphera.seed.runtime.js", hash: hash32(SEED_SPEC) },
          { kind: "Score", tones: clone(SEED_SPEC.tones), shells: surface.shells || [] },
          { kind: "DSP", source: "sphera.audio.rig.js", synthesis: "Web Audio" },
          { kind: "Renderer", source: "sphera.goose.train.assembled.html", runtime: "Three.js + Canvas2D" },
          { kind: "Manifest", source: "runtime export", dependencies: [0, 1, 2, 3] }
        ],
        checkpoint: clone(this.checkpoint),
        surface: { ...clone(this.surfaceState), ...clone(surface) }
      };
    }

    async sealedManifest(surface = {}) {
      const manifest = this.manifest(surface);
      const canonical = canonicalJSON(manifest);
      const bytes = new TextEncoder().encode(canonical);
      const digest = global.crypto?.subtle
        ? await global.crypto.subtle.digest("SHA-256", bytes)
        : null;
      const contentHash = digest
        ? `0x${Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, "0")).join("")}`
        : `fnv1a32:${hash32(canonical)}`;
      return { ...manifest, contentHash, canonicalBytes: bytes.length };
    }

    async downloadManifest(surface = {}, filename = "sphera-instrument-manifest.json") {
      const manifest = await this.sealedManifest(surface);
      const blob = new Blob([JSON.stringify(manifest, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const anchor = global.document.createElement("a");
      anchor.href = url;
      anchor.download = filename;
      anchor.click();
      URL.revokeObjectURL(url);
      this._emit("manifest", { contentHash: manifest.contentHash, filename });
      return manifest;
    }

    reset() {
      this.checkpoint = clone(CHECKPOINT);
      this.surfaceState = {};
      this.ss = hash32({ seed: SEED_SPEC, checkpoint: this.checkpoint });
      if (this.persist && global.localStorage) global.localStorage.removeItem(this.storageKey);
      this._emit("reset");
    }
  }

  SpheraSeedRuntime.SPEC = SEED_SPEC;
  SpheraSeedRuntime.CHECKPOINT = CHECKPOINT;
  SpheraSeedRuntime.canonicalJSON = canonicalJSON;
  SpheraSeedRuntime.hash32 = hash32;
  global.SpheraSeedRuntime = SpheraSeedRuntime;
})(typeof window !== "undefined" ? window : globalThis);
