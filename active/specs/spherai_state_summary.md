# Spherai State Summary

Status: active handoff document

Purpose: give a new developer enough context to take over work on Spherai without inheriting the whole project history by osmosis.

This document is deliberately more narrative than the composability matrix. It is meant to answer:

- what Spherai currently is in this repo
- what parts are real vs speculative
- what it can do today
- what we believe it is trying to become
- what needs to be protected while development continues

For the more table-heavy breakdown of terms, mechanics, and blanks, see `active/specs/spherai_kernel_composability_matrix.md`.

## Intro

Spherai is currently being treated less like a finished product and more like an instrument under construction.

The important distinction is that we are not trying to fully define the final game, social platform, or world architecture yet. That path produces fake certainty too early. The current work is exploratory and kernel-first. We are trying to understand whether Spherai can function as a powerful, composable substrate for:

- living state
- field simulation
- particle aggregation
- intentional perturbation
- identity divergence
- visually legible emergence

The guiding intuition is that Spherai is a personal interface-organism: something like a living device, field instrument, or companion substrate. Two instances may begin from nearly identical starting conditions, but they should be able to diverge meaningfully through interaction, perturbation, memory, timing, and resonance.

That is the vision. The implementation is not there yet, but the repo now contains a cleaner split between exploratory Spherai work and goose-specific artifacts, which makes the next development steps much easier to reason about.

## Current Repo Shape

The current active surfaces are split into separate lanes:

- `active/modules/spherai/`
  - the canonical Spherai interface lane
- `active/modules/kernel/`
  - lower-level field and visualization experiments
- `active/modules/goose/`
  - goose-facing and legacy mixed-world artifacts
- `active/modules/Server/`
  - goose-specific backend/server work
- `active/specs/`
  - written specifications, state notes, and exploratory worksheets

This separation matters. Spherai is no longer being treated as interchangeable with the goose game. Goose elements may still matter as motifs, actors, or test cases, but they are no longer allowed to define the entire Spherai surface.

## What Exists Right Now

### 1. A canonical Spherai interface surface

The current top-level Spherai surface is:

- `active/modules/spherai/spherai.kernel.html`

This page is not a full game. It is a kernel-facing interface that presents Spherai as:

- a field simulator
- a stateful interface
- a living or breathing visual surface
- a place to experiment with operator placement and emergent flow

It already supports:

- placing field operators into a live particle field
- toggling vector-field visualization
- resetting and reseeding particle behavior
- tracking a simple evolving state ladder
- treating “goose” as a trace motif instead of the whole experience

This is useful because it gives us a direct sandbox for interaction and feel, without forcing the entire fictional or gameplay stack to be solved first.

### 2. A lower-level field weaving prototype

The most direct mechanics sandbox is:

- `active/modules/kernel/field.weaving.prototype.html`

This prototype is important because it is currently the clearest expression of the field model. It demonstrates:

- particles moving through a continuous vector field
- composition of multiple operator types
- visible trail formation
- qualitative differences between attraction, repulsion, vortex, shear, and pulse operators

It is not yet the full Spherai kernel, but it is one of the clearest proofs that the system can already produce legible behavior from a small mechanic set.

### 3. Legacy mixed Spherai/goose artifacts

Older HTML artifacts now live in:

- `active/modules/goose/grok.master.3.5.html`
- `active/modules/goose/sphera.3.5.html`

These pages matter historically because they contain some of the strongest expressive ideas, including:

- identity and gravity as progression
- a more theatrical “living” feeling
- SQUID-linked state flavor
- goose-specific ritual and growth logic

But they are not currently the canonical direction for Spherai. They are best treated as motif-heavy prototypes or idea mines, not as the clean architectural base.

### 4. Existing written spec material

The current written sources are split across:

- `active/specs/squidvm_spec.md`
- `active/specs/Sphera.v0.6.md`
- `active/modules/spherai/# 🪿 SPHERAI × RNW.txt`
- `active/specs/spherai_kernel_composability_matrix.md`

These documents are valuable, but they do not all operate at the same layer. Some are closer to semantic/state infrastructure, some are rich fiction-mechanic hybrids, and some are cleanup/specification passes done specifically to expose blanks.

## What Spherai Can Do Currently

At a practical level, the current Spherai work can already do a few real things:

### It can render a live field as a manipulable system

This is the strongest implemented capability right now. The code already shows that Spherai can function as a live visual field where:

- particles move continuously
- user actions perturb the field
- multiple operator types combine into new motion patterns
- the system can feel organism-like rather than purely static UI

### It can support the beginnings of a stateful identity layer

Even though the exact semantics are still unresolved, the current material already treats identity as more than a name string. Across the prototypes and specs, identity is associated with things like:

- SQUID/SQD state identity
- gravity
- frequency
- progression
- memory/reference count

This means Spherai is already leaning toward “stateful organism” instead of “tool skin.”

### It can express distinct mechanics through a small operator vocabulary

The operator set is still small, but it is already expressive enough to suggest a real design space:

- singularity attract
- singularity repulse
- vortex clockwise
- vortex counterclockwise
- shear
- pulse

That is enough to test whether emergence comes from composition rather than from bespoke content scripting.

### It can host motif-specific content without collapsing into that motif

This is newer, but important. The repo structure now allows Spherai to include goose traces, mythology, or specific actor classes without requiring Spherai itself to be a goose product. That gives us room to test motifs as inhabitants of the kernel instead of as its definition.

## What We Think Spherai Is Trying To Become

This section is intentionally written as direction, not final design.

Spherai appears to be converging toward a system with the following character:

- a personal interface, not a generic menu shell
- a living state engine, not just a dashboard
- a field instrument, where user action perturbs a simulation substrate
- a visualizer of hidden structure, not just a renderer of objects
- a place where similar starting conditions can diverge into distinct identities

The most promising version of Spherai would let a person:

- influence a field
- discover stable or unstable structures
- learn how elements aggregate and interfere
- develop a distinct state signature over time
- read the world through a semi-living interface that is partly theirs and partly autonomous

In other words, Spherai is trending toward something between:

- a digivice
- a laboratory instrument
- a state companion
- a simulation console
- a personal world-sense organ

That is the useful framing to preserve during further development.

## What Is Still Unresolved

The work is promising, but several core definitions are still not stable.

### 1. The kernel does not yet have a unified perturbation model

This is probably the biggest missing piece.

Right now the material gestures toward many different kinds of input:

- operator placement
- honk/pulse emission
- kerplunk rod vectors
- word injection
- beat/rhythm injection
- collision
- tarot/random draws
- breath modulation

These feel related, but they are not yet normalized into one common event model. Until that happens, the system risks turning into a bundle of unrelated mechanics.

### 2. Resonai exists conceptually, but not computationally

“Resonai” looks like it wants to be a crucial concept: stable aggregate states, chords, or named equilibria inside the kernel.

The problem is that it is still mostly poetic and conceptual. We do not yet have:

- a canonical data structure
- a stability rule
- a detection method
- a way to compute one from runtime state

Until we do, Spherai lacks a clear target object for many of its most interesting mechanics.

### 3. Several state variables are still conceptually overloaded

The current language mixes together several different kinds of “charge”:

- gravity
- mass
- pressure
- certainty
- resonance
- frequency

Some of those may be related, but they should not all stand in for one another. A new developer should be careful not to reinforce that ambiguity accidentally.

### 4. There are multiple competing state ladders

Depending on which source you read, the system currently has different state progressions:

- blind -> sighted
- embryonic -> blind -> sighted -> dormant
- blind -> sighted -> resonant -> hatched
- goose-specific ladders like conductor, engineer, ouroboros

These should not be collapsed prematurely. They probably refer to different kinds of progression:

- kernel maturation
- entity maturation
- motif-specific progression
- resonance progression

### 5. Aggregate structures are not yet measurable enough

We talk about constellations, clusters, patterns, shells, and stable forms. But we still need explicit functions for:

- detecting a constellation
- measuring stability
- deciding when a pattern is meaningful
- distinguishing intentional structure from noise

Without that, we can describe emergence but not reliably build on it.

## What Needs To Be Protected

If another developer takes over, these are the things they should avoid breaking.

### Protect the split between Spherai and goose

Do not allow the Spherai surface to drift back into “the goose interface with extra ideas.”

Goose is allowed to be:

- a motif
- a lineage
- an actor class
- a ritual structure
- a test case

But Spherai should remain the broader kernel/interface substrate.

### Protect exploration over false certainty

Do not rush toward a final MMO architecture, game loop, or lore hierarchy just because the current material is evocative.

The right move is still:

- clarify mechanics
- define runtime objects
- reduce conceptual overlap
- test composability
- identify where emergence is real versus merely aesthetic

### Protect composability as the design filter

The system should be judged less by how cool it sounds and more by whether a small number of primitives can create:

- a wide range of behavior
- stable and unstable forms
- interpretable changes
- distinct outcomes from similar initial conditions

If new mechanics do not compose with the kernel, they are probably noise.

## Best Current Reading Order For A New Developer

If someone is taking over development, this is the best order to get oriented:

1. `active/specs/spherai_state_summary.md`
2. `active/specs/spherai_kernel_composability_matrix.md`
3. `active/modules/spherai/spherai.kernel.html`
4. `active/modules/kernel/field.weaving.prototype.html`
5. `active/modules/spherai/# 🪿 SPHERAI × RNW.txt`
6. `active/specs/Sphera.v0.6.md`
7. `active/specs/squidvm_spec.md`
8. `active/modules/goose/grok.master.3.5.html`

That order moves from:

- overall framing
- to mechanic clarity
- to current working surface
- to lower-level sandbox
- to older idea-rich material

## Best Next Development Moves

The best next steps are still spec-first, not feature-first.

### 1. Define a canonical perturbation event

This is likely the most valuable next spec pass. If all meaningful interactions can be expressed as one event family, the kernel becomes much more believable.

### 2. Define the runtime particle schema and update loop

We need a clearer answer to:

- what a particle is
- which fields are essential
- how shell affinity changes
- how pressure/certainty/resonance are updated

### 3. Define Resonai computationally

This is a critical missing bridge between “beautiful fiction” and “composable system.”

### 4. Define aggregate detection

We need a way to tell when a structure is:

- random
- persistent
- stable
- meaningful
- nameable

### 5. Keep implementation lightweight until the above stabilize

The current HTML prototypes are appropriate. A heavy framework migration or premature productization would likely hide problems instead of solving them.

## Handoff Notes

If you are taking over this project, the most important thing to understand is this:

Spherai is not currently a finished feature set waiting to be cleaned up. It is an active search for a kernel that is both expressive and composable.

The repository already contains enough material to show that the direction is real:

- field behavior is visually legible
- interaction primitives already feel distinct
- identity/state concepts are already present
- the separation between motif and substrate is getting cleaner

But the project is still at the stage where specification quality matters more than content volume.

If you continue this work well, your job is not to add lots of stuff. Your job is to make the existing ideas more explicit, more separable, more measurable, and more capable of combining cleanly.

