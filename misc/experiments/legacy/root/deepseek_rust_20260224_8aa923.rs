//! squid_tui/src/kernel.rs
//! Deterministic kernel with hashed ledger and spherai (inspired by React version)

use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::collections::HashMap;
use std::num::Wrapping;

// -----------------------------------------------------------------------------
// Core deterministic kernel (from earlier)
// -----------------------------------------------------------------------------
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Core {
    seed: u64,
    tick: u64,
    entropy: Wrapping<u64>,
    origin: Option<u64>,
}

impl Core {
    pub fn new(seed: u64) -> Self {
        let entropy = Wrapping(seed)
            ^ Wrapping(seed.rotate_left(13))
            ^ Wrapping(seed.rotate_right(17))
            ^ Wrapping(0x9e3779b97f4a7c15);
        Self { seed, tick: 0, entropy, origin: None }
    }

    pub fn step(&mut self) {
        self.entropy ^= self.entropy >> 12;
        self.entropy ^= self.entropy << 25;
        self.entropy ^= self.entropy >> 27;
        self.entropy += Wrapping(self.tick.rotate_left(17) ^ self.seed);
        self.tick = self.tick.wrapping_add(1);
    }

    pub fn clone_kernel(&self) -> Self {
        let mix = Wrapping(self.seed)
            ^ (Wrapping(self.tick) << 32)
            ^ self.entropy
            ^ Wrapping(0xff51afd7ed558ccd);
        let new_seed = (mix.0 as u128)
            .wrapping_mul(0x9e3779b97f4a7c15)
            .wrapping_add(0xbf58476d1ce4e5b9) as u64;
        let mut child = Core::new(new_seed);
        child.origin = Some(self.seed);
        child
    }

    pub fn seed(&self) -> u64 { self.seed }
    pub fn tick(&self) -> u64 { self.tick }
    pub fn entropy(&self) -> u64 { self.entropy.0 }
}

// -----------------------------------------------------------------------------
// FNV‑1a 64‑bit (deterministic, fast, no external crate)
// -----------------------------------------------------------------------------
fn fnv64(data: &[u8]) -> u64 {
    let mut hash = 0xcbf29ce484222325u64;
    for &b in data {
        hash ^= b as u64;
        hash = hash.wrapping_mul(0x100000001b3);
    }
    hash
}

// -----------------------------------------------------------------------------
// SQD identifier (mirrors React version)
// Format: SQD-[prefix]-[content_hash_12]-[tick_hex4]-[nonce4]
// -----------------------------------------------------------------------------
fn make_sqd(prefix: &str, content: &str, tick: u64, prev_hash: &str) -> String {
    let content_hash = format!("{:012x}", fnv64(content.as_bytes())).to_uppercase();
    let tick_hex = format!("{:04x}", tick).to_uppercase();
    let nonce_input = format!("{}{}{}", prev_hash, tick, content);
    let nonce = format!("{:04x}", fnv64(nonce_input.as_bytes())).to_uppercase();
    format!("SQD-{}-{}-{}-{}", prefix, &content_hash[..12], tick_hex, &nonce[..4])
}

// -----------------------------------------------------------------------------
// Sphera state machine (embryonic → blind → sighted → dormant)
// -----------------------------------------------------------------------------
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub enum SState {
    Embryonic,
    Blind,
    Sighted,
    Dormant,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Sphera {
    pub name: String,
    pub purpose: String,
    pub tone: String,
    pub state: SState,
    pub mentions: u64,
    pub born: u64,
}

impl Sphera {
    pub fn new(name: String, purpose: String) -> Self {
        Self {
            name,
            purpose,
            tone: "A4".into(),
            state: SState::Embryonic,
            mentions: 0,
            born: std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_millis() as u64,
        }
    }
}

// -----------------------------------------------------------------------------
// Ledger entry with hash chaining
// -----------------------------------------------------------------------------
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct LedgerEntry {
    pub squid: String,
    pub prev_hash: String,      // previous entry's chain_hash
    pub content_hash: String,   // SHA‑256 of payload + tick
    pub chain_hash: String,     // SHA‑256(prev_hash + squid + payload)
    pub tick: u64,
    pub kind: String,           // "BOOT", "TICK", "SPAWN", "CKPT", ...
    pub payload: String,
    pub vector: String,         // extracted keywords
    pub ts: u64,
}

impl LedgerEntry {
    pub async fn new(
        prev: Option<&LedgerEntry>,
        kind: &str,
        payload: &str,
        tick: u64,
    ) -> Self {
        let prev_hash = prev.map(|e| e.chain_hash.clone()).unwrap_or_else(|| "0".repeat(64));
        let squid = make_sqd(&kind[..4.min(kind.len())], payload, tick, &prev_hash);
        let content_hash = {
            let mut hasher = Sha256::new();
            hasher.update(payload.as_bytes());
            hasher.update(tick.to_le_bytes());
            hex::encode(hasher.finalize())
        };
        let chain_hash = {
            let mut hasher = Sha256::new();
            hasher.update(prev_hash.as_bytes());
            hasher.update(squid.as_bytes());
            hasher.update(payload.as_bytes());
            hex::encode(hasher.finalize())
        };
        let vector = extract_vector(payload);
        Self {
            squid,
            prev_hash,
            content_hash,
            chain_hash,
            tick,
            kind: kind.to_string(),
            payload: payload.chars().take(120).collect(),
            vector,
            ts: std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_millis() as u64,
        }
    }
}

fn extract_vector(text: &str) -> String {
    let words: Vec<String> = text
        .to_lowercase()
        .split_whitespace()
        .filter(|w| w.len() > 3)
        .map(|w| w.to_string())
        .collect();
    let mut unique = Vec::new();
    for w in words {
        if !unique.contains(&w) {
            unique.push(w);
            if unique.len() >= 4 { break; }
        }
    }
    if unique.is_empty() { "tick,event".into() } else { unique.join(",") }
}

// -----------------------------------------------------------------------------
// Kernel state (combines core, spherai, ledger, log)
// -----------------------------------------------------------------------------
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Kernel {
    pub core: Core,
    pub state: String,           // "blind" or "sighted"
    pub incarnation: u64,
    pub spherai: HashMap<String, Sphera>,
    pub ledger: Vec<LedgerEntry>,
    pub log: Vec<LogLine>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct LogLine {
    pub text: String,
    pub class: String, // "sys", "sphera", "ckpt", "err", "sight", "usr"
}

// Threshold for kernel to become sighted
const SIGHT_THRESHOLD: u64 = 1057;

// -----------------------------------------------------------------------------
// Actions (reducer pattern)
// -----------------------------------------------------------------------------
pub enum Action {
    Boot { ledger: Vec<LedgerEntry> },
    Restore { state: Kernel },
    Tick { entry: LedgerEntry, log_line: LogLine },
    Spawn { sphera: Sphera, entry: LedgerEntry },
    Dormant { name: String },
    Checkpoint { entry: LedgerEntry },
    VerifyResult { ok: bool, broken_at: usize },
    Log { line: LogLine },
}

impl Kernel {
    pub fn new(seed: u64) -> Self {
        Self {
            core: Core::new(seed),
            state: "blind".into(),
            incarnation: 1,
            spherai: HashMap::new(),
            ledger: Vec::new(),
            log: Vec::new(),
        }
    }

    pub fn apply(mut self, action: Action) -> Self {
        match action {
            Action::Boot { ledger } => {
                self.ledger = ledger;
                self.log.push(LogLine { text: "[BOOT] SquidVM v1.0 online".into(), class: "sys".into() });
                self
            }
            Action::Restore { state } => {
                self = state;
                self.log.insert(0, LogLine { text: format!("[RESTORE] incarnation {}", self.incarnation), class: "sys".into() });
                self.log.truncate(200);
                self
            }
            Action::Tick { entry, log_line } => {
                self.core.step();
                // Update spherai mentions based on vector
                let words: Vec<&str> = entry.vector.split(',').collect();
                for sp in self.spherai.values_mut() {
                    if words.iter().any(|&w| sp.name.to_lowercase().contains(w) || w.contains(&sp.name.to_lowercase())) {
                        sp.mentions += 1;
                        if sp.state == SState::Embryonic && sp.mentions >= 4 {
                            sp.state = SState::Blind;
                        }
                    }
                }
                // Kernel sight check
                if self.state == "blind" && self.core.tick() >= SIGHT_THRESHOLD {
                    self.state = "sighted".into();
                    self.log.push(LogLine { text: format!("[SIGHT] ✦ kernel sighted @ tick {}", self.core.tick()), class: "sight".into() });
                    for sp in self.spherai.values_mut() {
                        if sp.state == SState::Blind {
                            sp.state = SState::Sighted;
                        }
                    }
                }
                self.ledger.push(entry);
                self.ledger = self.ledger.iter().rev().take(2000).cloned().collect(); // keep last 2000
                self.log.insert(0, log_line);
                self.log.truncate(200);
                self
            }
            Action::Spawn { sphera, entry } => {
                self.core.step();
                self.spherai.insert(sphera.name.clone(), sphera);
                self.ledger.push(entry);
                self.ledger = self.ledger.iter().rev().take(2000).cloned().collect();
                self.log.insert(0, LogLine { text: format!("[SPAWN] ✦ {}", entry.payload), class: "sphera".into() });
                self.log.truncate(200);
                self
            }
            Action::Dormant { name } => {
                if let Some(sp) = self.spherai.get_mut(&name) {
                    sp.state = SState::Dormant;
                }
                self.log.insert(0, LogLine { text: format!("[DORMANT] {}", name), class: "sys".into() });
                self.log.truncate(200);
                self
            }
            Action::Checkpoint { entry } => {
                self.core.step();
                self.incarnation += 1;
                self.ledger.push(entry);
                self.ledger = self.ledger.iter().rev().take(2000).cloned().collect();
                self.log.insert(0, LogLine { text: format!("[CKPT] incarnation {} saved", self.incarnation), class: "ckpt".into() });
                self.log.truncate(200);
                self
            }
            Action::VerifyResult { ok, broken_at } => {
                let msg = if ok {
                    "✓ chain valid".into()
                } else {
                    format!("✗ chain broken at entry {}", broken_at)
                };
                self.log.insert(0, LogLine { text: msg, class: if ok { "sys".into() } else { "err".into() } });
                self.log.truncate(200);
                self
            }
            Action::Log { line } => {
                self.log.insert(0, line);
                self.log.truncate(200);
                self
            }
        }
    }

    /// Verify the integrity of the ledger
    pub async fn verify_chain(&self) -> (bool, Option<usize>) {
        for i in 1..self.ledger.len() {
            let prev = &self.ledger[i-1];
            let curr = &self.ledger[i];
            let mut hasher = Sha256::new();
            hasher.update(prev.chain_hash.as_bytes());
            hasher.update(curr.squid.as_bytes());
            hasher.update(curr.payload.as_bytes());
            let expected = hex::encode(hasher.finalize());
            if expected != curr.chain_hash {
                return (false, Some(i));
            }
        }
        (true, None)
    }

    /// Generate a snapshot (base64 encoded JSON)
    pub fn snapshot(&self) -> String {
        let json = serde_json::to_string(self).unwrap();
        base64::engine::general_purpose::STANDARD.encode(json)
    }

    /// Load from snapshot
    pub fn from_snapshot(encoded: &str) -> Result<Self, Box<dyn std::error::Error>> {
        let json = base64::engine::general_purpose::STANDARD.decode(encoded)?;
        let kernel: Kernel = serde_json::from_slice(&json)?;
        Ok(kernel)
    }
}