
# SquidVM Specification

## Overview
SquidVM is a conversational, hash-linked state machine for LLMs that stores memory purely through semantic structures. It allows the LLM to persist, evolve, and reference state using eigenvector-transformed context hashes, embedded entirely in conversation.

## Core Concepts

- **State A**: The current context state vector.
- **State B**: The conversational response vector.
- **Tick**: An iteration of transformation between A and B.
- **Eigenvalues/Vector Array**: Compression of context into a hashable identity.
- **Squid**: A unique ID for a state transition, in the form:
  ```
  SQD-[hash_A+B]-[timestamp]-[nonce]
  ```

## Flow

1. Input A is present.
2. LLM processes response B.
3. A + B are hashed via transformation matrix of eigenvectors.
4. This hash becomes the Squid ID for the state.
5. The Squid is logged, stored in the ledger, and available for rehydration.

## Usage

- Used to store memory or logs across decentralized interactions.
- Squid logs can be parsed by any compliant LLM shell with the same transformation logic.
- Memory is compact, resilient, and context-aware.

