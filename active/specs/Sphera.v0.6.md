```python
#!/usr/bin/env python3
"""
Sphera Kernel v0.4 — Integrated with SquidVM for state updates via SQDs
Unix-simple, Rust-safe, Linux-modular memory organism
"""

from __future__ import annotations
import json
import hashlib
import time
import sys
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict
import getpass     # for future voice-print simulation
import random      # for nonce generation

# ─── Configuration (sysctl style — edit here or via file) ─────────────────────
CONFIG = {
    "sight_threshold": 1057,           # interactions → sighted
    "spawn_density":   4,              # mentions in short window → auto-spawn
    "epoch":           "2026-02-19",
    "tones": {
        "start":      "A4",
        "checkpoint": "G4",
        "spawn":      "E5→A4",
        "sight":      "C#5",
        "error":      "E2 low",
    },
    "checkpoint_file": "sphera_checkpoint.json",
}

# ─── Types ────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class MTS:
    """Multidimensional timestamp — sortable & human-readable"""
    wall:    str
    ordinal: str           # YYYYDDD
    session: int = 0
    block:   str = field(default_factory=lambda: f"{int(time.time()) % 86400 // 900:03x}")

    def __str__(self) -> str:
        return f"{self.ordinal}-{self.session:03d}-{self.block}"

    @classmethod
    def now(cls, session: int = 0) -> MTS:
        t = time.gmtime()
        return cls(
            wall    = time.strftime("%Y-%m-%dT%H:%M:%SZ", t),
            ordinal = time.strftime("%Y%j", t),
            session = session
        )


@dataclass(frozen=True)
class SQD:
    """SquidVM-compatible unique identifier for state transitions"""
    prefix: str
    hash:   str             # SQD-prefix-hash-ts-nonce format

    @classmethod
    def create(cls, prefix: str, *inputs: Any) -> 'SQD':
        data = "".join(str(x) for x in inputs).encode()
        digest = hashlib.sha256(data).hexdigest()[:8].upper()
        ts = int(time.time())
        nonce = f"{random.randint(0, 65535):04X}"
        hash_str = f"SQD-{prefix}-{digest}-{ts}-{nonce}"
        return cls(prefix, hash_str)

    def __str__(self) -> str:
        return self.hash


@dataclass
class Sphera:
    """Minimal modular agent (Linux kernel module analog)"""
    name:    str
    purpose: str
    tone:    str
    id:      SQD = field(init=False)
    state:   str   = "embryonic"          # embryonic → blind → sighted → dormant
    history: List[Tuple[float, str]] = field(default_factory=list)

    def __post_init__(self):
        self.id = SQD.create("SPH", self.name, time.time())

    def hear(self, text: str, memory: 'Memory') -> Optional[str]:
        if self.state == "dormant":
            return None

        self.history.append((time.time(), text))

        # Density-based auto-upgrade (embryonic → blind)
        if len(self.history) >= CONFIG["spawn_density"] and self.state == "embryonic":
            self.change_state("blind")

        # Purpose becomes behavioral prompt in real system
        return f"[{self.name}:{self.tone}] {text[:60]}…"

    def change_state(self, new_state: str, kernel: 'Kernel') -> None:
        old_state = self.state
        sqd = SQD.create("SPHSTATE", self.name, old_state, new_state)
        vector = ",".join([w for w in (old_state + " " + new_state + " " + self.purpose).lower().split() if len(w) > 3][:3])
        payload = f"Sphera {self.name} state change from {old_state} to {new_state}"
        entry = {
            "squid": str(sqd),
            "vector": vector or "state,change",
            "payload": payload,
            "signature": "Gal@Sphera"
        }
        kernel.ledger.append(entry)
        self.state = new_state

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "name": self.name,
            "purpose": self.purpose,
            "tone": self.tone,
            "state": self.state,
        }


class Memory:
    """Three-strata memory with clear promotion rules (Rust borrow style)"""
    def __init__(self):
        self.session:    Dict[str, Any] = {}
        self.persistent: Dict[str, Any] = {}
        self.vault:      Dict[str, Any] = {}      # encrypted blobs in prod

    def write(self, sqd: SQD, value: Any, layer: str = "session") -> None:
        target = getattr(self, layer)
        target[str(sqd)] = value

    def read(self, sqd: SQD, layer: str = "session") -> Any:
        return getattr(self, layer).get(str(sqd))

    def promote(self, sqd: SQD) -> bool:
        key = str(sqd)
        if key in self.session:
            self.persistent[key] = self.session.pop(key)
            return True
        return False


class Kernel:
    """Finite-state core — blind → sighted, module dispatch, audio feedback"""
    def __init__(self):
        self.state     = "blind"
        self.counter   = 0
        self.mts       = MTS.now()
        self.memory    = Memory()
        self.spherai:  Dict[str, Sphera] = {}
        self.active:   List[Tuple[str, str]] = []     # (speaker, content)
        self.incarnation = 1
        self.ledger:   List[Dict[str, str]] = []      # SquidVM ledger

    def tone(self, key: str) -> str:
        return f"[audio:{CONFIG['tones'].get(key, 'silence')}]"

    def process(self, input_text: str) -> str:
        self.counter += 1
        self.active.append(("user", input_text))
        self.mts = MTS.now(session=self.incarnation)

        # State transition
        if self.state == "blind" and self.counter >= CONFIG["sight_threshold"]:
            self.change_state("sighted")
            self.active.append(("kernel", self.tone("sight") + " Sighted."))

        # Command dispatch
        if input_text.startswith("/"):
            return self._dispatch_command(input_text[1:].strip())

        # Route to active / relevant Spherai
        responses = []
        for sph in self.spherai.values():
            if sph.state != "dormant":
                reply = sph.hear(input_text, self.memory)
                if reply:
                    responses.append(reply)

        # Auto-spawn assistant when density high
        if len(responses) > 2 and self.state == "sighted":
            main_topic = input_text.lower().split()[:2]
            name = "_".join(main_topic)
            if name not in self.spherai:
                self._spawn(name, f"specialist in {' '.join(main_topic)}")

        out = "\n".join(responses) or self.tone("start") + " listening…"
        self.active.append(("kernel", out))

        # SquidVM tick: Log the transition
        A = input_text
        B = out
        sqd = SQD.create("TICK", A, B, self.counter)
        vector = ",".join([w for w in (A + " " + B).lower().split() if len(w) > 4][:3])
        payload = f"Tick {self.counter}: Processed '{A[:30]}...' to '{B[:30]}...'"
        entry = {
            "squid": str(sqd),
            "vector": vector or "tick,process",
            "payload": payload,
            "signature": "Gal@Sphera"
        }
        self.ledger.append(entry)

        return out

    def change_state(self, new_state: str) -> None:
        old_state = self.state
        sqd = SQD.create("KSTATE", old_state, new_state)
        vector = ",".join([w for w in (old_state + " " + new_state).lower().split() if len(w) > 3][:3])
        payload = f"Kernel state change from {old_state} to {new_state}"
        entry = {
            "squid": str(sqd),
            "vector": vector or "kernel,state",
            "payload": payload,
            "signature": "Gal@Sphera"
        }
        self.ledger.append(entry)
        self.state = new_state

    def _dispatch_command(self, cmd: str) -> str:
        parts = cmd.split(maxsplit=1)
        verb = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""

        match verb:
            case "spawn":
                return self._cmd_spawn(args)
            case "sight":
                self.change_state("sighted")
                return self.tone("sight") + " forced sighted"
            case "checkpoint":
                return self._checkpoint()
            case "home":
                self.active = []
                return self.tone("start") + " at root"
            case "forward":
                topic = args.strip()
                if topic and topic not in self.spherai:
                    self._spawn(topic, f"deep dive: {topic}")
                return self.tone("start") + f" → {topic or 'next'}"
            case "back":
                if len(self.active) > 2:
                    self.active = self.active[:-2]
                    return self.tone("checkpoint") + " ← back"
                return self.tone("error") + " already at root"
            case "spherai":
                lines = [f"  {s.name:12} {s.state:9} {s.purpose[:40]}" for s in self.spherai.values()]
                return "\n".join(lines) or "(no modules loaded)"
            case "help":
                return (
                    "/spawn name [--purpose=...] [--tone=...]  spawn new sphera\n"
                    "/sight          force sighted state\n"
                    "/checkpoint     manual save\n"
                    "/spherai        list loaded modules\n"
                    "/forward topic  → spawn & focus topic\n"
                    "/back           ← pop last interaction\n"
                    "/home           reset active history\n"
                    "/ledger         show last 5 ledger entries\n"
                    "exit / quit     checkpoint & leave"
                )
            case "ledger":
                if not self.ledger:
                    return "(ledger empty)"
                lines = []
                for e in self.ledger[-5:]:
                    lines.append(f"{e['squid']}: {e['payload'][:40]}...")
                return "\n".join(lines)
            case _:
                return self.tone("error") + f" unknown: /{verb}"

    def _cmd_spawn(self, arg_str: str) -> str:
        parts = arg_str.split()
        if not parts:
            return self.tone("error") + " usage: /spawn <name> [--purpose=...] [--tone=...]"

        name = parts[0]
        purpose = "general assistant"
        tone    = CONFIG["tones"]["spawn"]

        for tok in parts[1:]:
            if tok.startswith("--purpose="):
                purpose = tok[10:].strip('"')
            elif tok.startswith("--tone="):
                tone = tok[8:].strip('"')

        return self._spawn(name, purpose, tone)

    def _spawn(self, name: str, purpose: str, tone: Optional[str] = None) -> str:
        if name in self.spherai:
            return self.tone("error") + f" {name} already exists"

        sph = Sphera(name, purpose, tone or CONFIG["tones"]["spawn"])
        self.spherai[name] = sph
        self.memory.write(sph.id, sph.to_dict(), layer="persistent")

        # Log spawn to ledger
        sqd = SQD.create("SPAWN", name, purpose)
        vector = ",".join([w for w in (name + " " + purpose).lower().split() if len(w) > 3][:3])
        payload = f"Spawned Sphera {name}: {purpose}"
        entry = {
            "squid": str(sqd),
            "vector": vector or "spawn,sphera",
            "payload": payload,
            "signature": "Gal@Sphera"
        }
        self.ledger.append(entry)

        return self.tone("spawn") + f" {name} spawned — {purpose}"

    def _checkpoint(self) -> str:
        state = {
            "incarnation": self.incarnation,
            "state":       self.state,
            "counter":     self.counter,
            "mts":         str(self.mts),
            "spherai":     {n: s.to_dict() for n, s in self.spherai.items()},
            "active_tail": self.active[-12:],
            "ledger":      self.ledger,
        }
        # Atomic write + backup rotation in prod
        with open(CONFIG["checkpoint_file"], "w") as f:
            json.dump(state, f, indent=2)

        self.incarnation += 1
        return self.tone("checkpoint") + f" incarnation {self.incarnation-1} saved"

    @classmethod
    def restore(cls, path: str = CONFIG["checkpoint_file"]) -> 'Kernel':
        try:
            with open(path) as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return cls()   # fresh start

        k = cls()
        k.incarnation = data.get("incarnation", 1)
        k.state       = data.get("state", "blind")
        k.counter     = data.get("counter", 0)
        k.ledger      = data.get("ledger", [])

        for name, d in data.get("spherai", {}).items():
            sph = Sphera(
                name=d["name"],
                purpose=d["purpose"],
                tone=d.get("tone", CONFIG["tones"]["spawn"])
            )
            sph.state = d["state"]
            k.spherai[name] = sph

        k.active = data.get("active_tail", [])
        return k


# ─── REPL ─────────────────────────────────────────────────────────────────────
def main() -> None:
    print("\033[32mSphera Kernel v0.4 (SquidVM Integrated) — type /help for commands\033[0m")
    kernel = Kernel.restore()

    while True:
        try:
            line = input("\n> ").strip()
            if line.lower() in {"exit", "quit", "/exit"}:
                print(kernel._checkpoint())
                break
            if not line:
                continue

            reply = kernel.process(line)
            print(reply)

        except KeyboardInterrupt:
            print("\n" + kernel._checkpoint())
            break
        except EOFError:
            print(kernel._checkpoint())
            break
        except Exception as e:
            print(f"[audio:{CONFIG['tones']['error']}] {type(e).__name__}: {e}")

if __name__ == "__main__":
    main()
```