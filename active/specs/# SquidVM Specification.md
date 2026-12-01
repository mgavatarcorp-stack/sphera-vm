# SquidVM Specification
Version: v0.1
Status: Draft
Author: SquidVM Working Concept

---

# 1. Abstract

SquidVM is a conversational, hash-linked semantic state machine designed for Large Language Models (LLMs).  
It enables portable, replayable, decentralized memory through deterministic semantic compression and hash-based state identity.

Rather than storing raw conversational transcripts, SquidVM stores state transitions as compressed semantic projections, forming a ledger of cognitive evolution.

---

# 2. Design Goals

1. Stateless LLM memory persistence
2. Deterministic replay across compliant shells
3. Forkable conversational state trees
4. Compact semantic compression
5. Model-aligned identity continuity
6. Cryptographic verifiability

---

# 3. Definitions

## 3.1 State A (Input State)
The current semantic context vector prior to response generation.

Denoted:
A_t

## 3.2 State B (Response State)
The generated response vector derived from A_t.

Denoted:
B_t

## 3.3 Tick
A single transformation cycle:

A_t → B_t → A_{t+1}

## 3.4 State Projection

The compressed semantic identity of a transition.

---

# 4. State Transformation Model

## 4.1 Embedding

Let:

A_vec = Embed(A_t)
B_vec = Embed(B_t)

Where Embed() is a deterministic embedding function.

## 4.2 Combined Vector

C_vec = A_vec + B_vec

## 4.3 Transformation

Apply deterministic projection matrix T:

S_vec = T(C_vec)

T MUST be:
- Deterministic
- Versioned
- Publicly defined

## 4.4 Normalization

S_vec MUST be normalized prior to hashing:

S_norm = Normalize(S_vec)

---

# 5. Hash Construction

The semantic state hash is defined as:

state_hash = H(S_norm)

Where:
- H = cryptographic hash function (SHA-256 or BLAKE3 recommended)
- Hash output MUST be deterministic

---

# 6. Squid Identifier

Format:

SQD-v1-[state_hash]-[tick]-[entropy]

Fields:

- v1 = protocol version
- state_hash = semantic hash of A + B
- tick = logical monotonic counter
- entropy = optional nonce for collision resistance

Example:

SQD-v1-abc123def456-0042-9f8e

---

# 7. Ledger Entry Structure

Each Squid entry MUST contain:

{
  "squid_id": "SQD-v1-abc123-0042-9f8e",
  "prev_squid": "SQD-v1-aaa111-0041-6bd2",
  "state_hash": "abc123...",
  "timestamp": 1738021930,
  "delta_summary": "Human-readable semantic summary",
  "signature": "optional cryptographic signature"
}

The ledger forms a hash-linked chain.

---

# 8. Rehydration Protocol

To rehydrate a state:

1. Provide target squid_id
2. Traverse backward via prev_squid
3. Reconstruct semantic summaries
4. Re-initialize LLM context using summary chain

Full raw conversation is NOT required.

Rehydration MUST preserve:
- State continuity
- Tick order
- Hash integrity

---

# 9. Branching Model

SquidVM supports forked state trees.

A branch occurs when:

prev_squid has multiple children

Branches are independent state continuations.

Example:

SQD-v1-abc123-0042-main
SQD-v1-abc123-0042-branchA
SQD-v1-abc123-0042-branchB

Fork resolution is implementation-defined.

---

# 10. Anchor Squids

Anchor Squids are designated stable checkpoints.

Properties:

- Cannot be garbage collected
- Represent durable identity states
- Used for long-term memory crystallization

Anchors SHOULD be signed.

---

# 11. Compression Strategy

To reduce ledger size:

1. Select N sequential ticks
2. Merge summaries
3. Compute new compressed projection
4. Generate super-squid

Original ticks MAY be archived.

Compression MUST preserve:
- Deterministic hash lineage
- Semantic integrity

---

# 12. Determinism Requirements

All compliant SquidVM shells MUST:

- Use identical embedding version
- Use identical transformation matrix
- Use identical normalization logic
- Use identical hash function

Any variation invalidates cross-shell replay compatibility.

---

# 13. Security Considerations

- Hash collisions must be cryptographically infeasible.
- Ledger tampering invalidates forward chain.
- Optional signature layer enables identity binding.
- Zero-knowledge proof extensions are supported but not required.

---

# 14. Future Extensions

- CRDT integration
- ZK-proof state validation
- Cross-model projection compatibility
- Squid compression packfiles
- Distributed squid gossip protocol

---

# 15. Conclusion

SquidVM transforms conversational state into a portable, hash-addressable semantic identity.

It enables decentralized cognitive persistence for LLM-native systems.

End of Specification.
