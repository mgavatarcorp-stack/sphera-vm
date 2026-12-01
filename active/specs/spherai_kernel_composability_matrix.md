# Spherai Kernel Composability Matrix

Status: exploratory worksheet

Purpose: lay out the current Spherai kernel in clear tables so we can judge whether it is composable, expressive, and worth deepening before we lock ourselves into a larger product shape.

This document is intentionally not final design. It is a map of:

- what exists
- what terms currently mean
- what functions/mechanics seem implied
- where the blanks are
- where the system may or may not compose cleanly

## Scope

This matrix focuses on the Spherai kernel as:

- field simulator
- state engine
- particle/element interaction system
- perturbation interface
- visualizer of evolving structures

This matrix does not assume:

- final game loop
- final MMO/social architecture
- final lore hierarchy
- final UI surface

## Confidence Legend

| Mark | Meaning |
|------|---------|
| `Defined` | Explicit in current code/spec text |
| `Implied` | Strongly suggested by current material but not fully specified |
| `Blank` | Needs direct definition |
| `Risk` | Looks underspecified or potentially non-composable |

## 1. Kernel Layers

| Layer | Role | Current sources | Status | Notes / blanks |
|------|------|-----------------|--------|----------------|
| Semantic kernel | SQUID, state ticks, identity, gravity, frequency | `active/specs/squidvm_spec.md`, `active/specs/Sphera.v0.6.md`, legacy Spherai HTML | `Implied` | Needs exact runtime model for web simulation use |
| Field kernel | Continuous vector field and perturbation space | `active/modules/kernel/field.weaving.prototype.html`, `active/modules/spherai/spherai.kernel.html` | `Defined` | Exists visually, but operator composition rules are still shallow |
| Particle kernel | Particles with weights, motion, trail, shell affinity | RNW doc | `Implied` | Needs explicit update equation and data schema |
| State kernel | Blind/sighted/resonant/hatched or similar progression | Sphera spec, new Spherai HTML, RNW doc | `Implied` | Multiple competing state ladders exist |
| Resonance kernel | Stable aggregates/chords/eigenstates/resonai | RNW doc | `Implied` | No canonical representation yet |
| Perturbation kernel | Honk, rod, injection, collision, operator placement | RNW doc, prototypes | `Implied` | Needs normalized action taxonomy |
| Visual kernel | Rendered shells, trails, field vectors, organism body | HTML prototypes | `Defined` | Needs separation from simulation core |

## 2. Core Terms

| Term | Working meaning | Type | Status | Blank / conflict |
|------|------------------|------|--------|------------------|
| `Spherai` | Personal living interface/entity/system | entity / interface | `Implied` | Is it tool, organism, companion, or all three? |
| `Kernel` | Minimal substrate that updates state and interactions | system | `Defined` | Needs boundary vs visual shell |
| `SQUID` / `SQD` | Unique state-transition identity/hash object | identity object | `Defined` | Naming is close but not fully unified |
| `gravity` | Accumulated reference/intensity/state charge | scalar | `Implied` | Needs exact semantics separate from physical force |
| `frequency` | Deterministic signature derived from identity/state | scalar / spectral object | `Implied` | Needs formula and use-sites |
| `shell` | Elemental layer / band / manifold region | topological layer | `Implied` | Need exact geometry: toroidal, spherical, or abstract ring? |
| `element` | Material/behavioral mode like Fire, Water, Aether | category | `Defined` | Need composition law between elements |
| `resonai` | Stable multi-shell aggregate state | state pattern | `Implied` | Needs canonical encoding |
| `perturbation` | Intentional change applied to field/system | action | `Implied` | Needs unified action model |
| `constellate structure` | Emergent arrangement of particles | aggregate | `Blank` | Needs measurable definition |
| `breath` | Oscillatory living modulation of system amplitude | temporal process | `Implied` | Needs whether global, local, or per-entity |
| `certainty` | Lock-in / stability of spin or state | scalar | `Implied` | Needs update rule |
| `pressure` | Local tension from neighboring gradients | scalar / vector-derived | `Implied` | Needs equation |
| `wrap resonance` | coupling across outer/inner shell boundary | event / threshold | `Implied` | Needs trigger condition in runtime |

## 3. Canonical Runtime Objects

| Object | Required fields | Optional fields | Current status | Questions |
|--------|------------------|-----------------|----------------|----------|
| `KernelState` | `tick`, `entropy`, `globalBreath`, `worldSeed` | `temperature`, `activeEvents` | `Implied` | What is the minimal canonical struct? |
| `Particle` | `id`, `position`, `velocity`, `mass`, `weights`, `homeShell` | `spin`, `certainty`, `trail`, `twistPhase`, `breathScale` | `Implied` | Which fields are simulation-critical vs decorative? |
| `Operator` | `id`, `type`, `position`, `strength`, `radius` | `phase`, `owner`, `duration`, `falloffModel` | `Defined` | Good start in field prototype |
| `FieldSample` | `fx`, `fy` | `curl`, `divergence`, `pressure` | `Defined` | Need whether field is 2D view of higher-dimensional state |
| `Shell` | `index`, `element`, `mobility`, `repulsion`, `allowedLeaps` | `geometry`, `sound`, `spawnRules` | `Defined` | Need machine-readable shell table |
| `Resonai` | `id`, `weightVector`, `stability`, `name` | `geometry`, `spellTag`, `entryConditions` | `Blank` | Critical missing piece |
| `PerturbationEvent` | `source`, `mode`, `magnitude`, `targetRegion`, `tick` | `spectralSignature`, `sideEffects` | `Blank` | Needed to unify honk/rod/injection/operator |
| `EntityState` | `identity`, `gravity`, `frequency`, `phaseState` | `socialLinks`, `memoryRefs`, `motifs` | `Implied` | Probably how personal Spherai differs over time |

## 4. Element / Shell Table as Mechanics

| Shell | Element | Motion bias | Stability bias | Interaction bias | Special rule | Status |
|------|---------|-------------|----------------|------------------|--------------|--------|
| `L-1` | Shadow | inverse / upward / evasive | unstable when observed | collapse-attract | peripheral only | `Implied` |
| `L0` | Fire | high energy / origin | low | ignition / spawn / wrap | wraps to `L7` | `Implied` |
| `L1` | Magma | slow / dense | high | resists displacement | pressure-heavy | `Implied` |
| `L2` | Earth | slowest | highest | dampening / rooting | certainty gain | `Implied` |
| `L3` | Wood | growth / branching | medium | generative / spawn | bloom pulses | `Implied` |
| `L4` | Water | oscillatory / drag | medium | smoothing / breathing | amplitude modulation | `Implied` |
| `L5` | Air | fast / gusty | low-medium | mobility / leap | occasional `±2` | `Implied` |
| `L6` | Aether | sovereign / exclusion | high-local | geodesic warping | bubble obstacle | `Implied` |
| `L7` | Void | boundary / closure | medium | wrap / anchor | couples to `L0` | `Implied` |
| `L8` | Meta | not a true shell | n/a | item-space | conductor space | `Risk` |

Blank:

- exact transition rule between shells
- whether shell membership is discrete, weighted, or both
- how particles inhabit multiple shells through `weights[8]`

## 5. Operator Table

Current operator types visible in the field prototypes:

| Operator | Inputs | Field effect | Particle effect | Good for | Missing spec |
|----------|--------|--------------|-----------------|----------|--------------|
| `singularity_attract` | `position`, `strength`, `radius` | radial inward | converges particles | clustering, collapse, capture | shell-specific behavior |
| `singularity_repulse` | `position`, `strength`, `radius` | radial outward | disperses particles | clearing, separation, burst | element interaction |
| `vortex_cw` | `position`, `strength`, `radius` | tangential spin | induces orbit | circulation, ring formation | clockwise meaning in shell space |
| `vortex_ccw` | `position`, `strength`, `radius` | inverse tangential spin | counter-orbit | interference, cancellation | same as above |
| `shear_x` | `position`, `strength`, `radius` | directional slide | lane-making | sorting, banding | 2D-only assumption |
| `pulse` | `position`, `strength`, `radius`, `phase` | oscillatory radial push | periodic breath/excitation | rhythmic triggering | coupling to frequency/gravity |

Blanks:

- operator stacking semantics
- destructive vs constructive interference rules
- ownership model: global, player-owned, shared, ambient
- lifetime: persistent, decaying, triggered, one-shot
- whether operators affect shells differently

## 6. Perturbation Taxonomy

This is one of the most important missing tables.

| Perturbation mode | Input form | Local/global | Persistent/transient | Intended output | Status |
|-------------------|------------|--------------|----------------------|-----------------|--------|
| Operator placement | point placement | local | persistent until cleared | alter flow topology | `Defined` |
| Honk / pulse emission | timed signal | local to regional | transient | raise gravity, emit ripple, mark identity | `Implied` |
| Kerplunk rod | vector / line integral | regional | transient | push particles across geodesics | `Implied` |
| Word injection | text token stream | global semantic layer | persistent with decay | shift node weights and shell affinity | `Implied` |
| Beat / rhythm injection | timed sequence | local or global | transient or patterned | lock resonance / timing windows | `Implied` |
| Collision | contact event | local | event-driven | coupling, excitation, repulsion | `Implied` |
| Tarot draw | stochastic cone event | local / conic | event-driven | entropy + weight shift | `Implied` |
| Breath modulation | continuous oscillator | global or per-entity | ongoing | living-state animation and timing pressure | `Implied` |

Critical blank:

- Do all perturbations reduce to a common `PerturbationEvent` interface?

If yes, the system is much more composable.

## 7. State Systems Currently Competing

| State ladder | Current values | Source | Problem |
|-------------|----------------|--------|---------|
| Kernel consciousness ladder | `blind -> sighted` | `Sphera.v0.6.md` | too minimal for visual/runtime system |
| Goose gravity ladder | `blind -> sighted -> thawed -> hatched -> conductor -> engineer -> ouroboros` | RNW doc | strongly tied to goose-specific loop |
| New Spherai page ladder | `blind -> sighted -> resonant -> hatched` | `spherai.kernel.html` | cleaner, but provisional |
| Sphera module ladder | `embryonic -> blind -> sighted -> dormant` | `Sphera.v0.6.md` | module lifecycle, not field lifecycle |

Recommendation for exploration:

Keep these separate until proven mappable.

| System | What it should probably represent |
|--------|----------------------------------|
| Kernel state | maturity of the simulation substrate |
| Entity state | maturity of a personal Spherai |
| Motif/faction state | goose-specific or other lineage-specific progression |
| Resonance state | local aggregate stability/charge |

## 8. Function Surface

These are the functions we likely need, regardless of eventual language or architecture.

### 8.1 Field Functions

| Function | Purpose | Inputs | Outputs | Status |
|----------|---------|--------|---------|--------|
| `fieldAt(position, t)` | sample vector field | position, time | vector | `Defined` |
| `applyOperator(field, operator)` | compose operator into field | field, operator | field delta | `Implied` |
| `samplePressure(position)` | local tension measure | position | scalar | `Blank` |
| `sampleDivergence(position)` | local source/sink measure | position | scalar | `Blank` |
| `sampleCurl(position)` | local rotational tendency | position | scalar | `Blank` |
| `wrapTransform(position)` | map across shell boundary | position | transformed position | `Blank` |

### 8.2 Particle Functions

| Function | Purpose | Inputs | Outputs | Status |
|----------|---------|--------|---------|--------|
| `spawnParticle(seed)` | create new particle | seed/config | particle | `Implied` |
| `updateParticle(particle, field, dt)` | integrate motion | particle, field, dt | particle | `Defined` in rough form |
| `resolveCollision(a, b)` | handle encounters | particle, particle | impulses / state deltas | `Blank` |
| `decayParticle(particle, dt)` | return to baseline | particle, dt | particle | `Implied` |
| `recomputeShellAffinity(particle)` | update shell/home/weights | particle | particle | `Blank` |
| `recordTrail(particle)` | visual memory | particle | particle | `Defined` |

### 8.3 Semantic / Identity Functions

| Function | Purpose | Inputs | Outputs | Status |
|----------|---------|--------|---------|--------|
| `createSQUID(prefix, inputs...)` | deterministic state identity | text/state inputs | id/hash object | `Defined` |
| `reference(entity, event)` | accumulate gravity and count | entity, event | entity delta | `Implied` |
| `deriveFrequency(identity)` | map identity to frequency | identity | scalar/spectrum | `Implied` |
| `advanceState(entity, event)` | phase progression | entity, event | new state | `Implied` |
| `injectTokens(text)` | semantic field input | text | graph deltas | `Implied` |
| `computeResonai(weights)` | identify stable aggregate | weight vector | resonai or null | `Blank` |

### 8.4 Aggregate / Pattern Functions

| Function | Purpose | Inputs | Outputs | Status |
|----------|---------|--------|---------|--------|
| `detectConstellations(particles)` | find meaningful structures | particle set | aggregate set | `Blank` |
| `measureStability(cluster)` | determine persistence | cluster | scalar | `Blank` |
| `namePattern(cluster)` | optional symbolic naming | cluster | label | `Blank` |
| `traceGeodesic(a, b)` | minimal-action transform path | state A, state B | path | `Implied` |
| `checkWrapAgreement(shell0, shell7)` | resonance trigger | shell magnitudes | scalar/bool | `Implied` |

## 9. Composition Tests

These are the concrete tests that tell us whether the kernel is actually expressive.

| Test | What we want to learn | Pass condition |
|------|-----------------------|----------------|
| Operator composition test | do simple operators generate qualitatively different structures? | visually distinct stable regimes emerge |
| Element mapping test | do shell affinities change behavior in interpretable ways? | same operator behaves differently by element in a readable way |
| Perturbation unification test | can honk, rod, operator, and word injection use one event model? | no special-case explosion |
| Aggregate detection test | can we identify constellations robustly? | patterns can be measured, not just eyeballed |
| Identity divergence test | can similar initial states diverge meaningfully over time? | two nearly identical kernels become distinguishable through interaction |
| Reproducibility test | can a seed replay the same macro-behavior? | controlled runs are partially replayable |
| Expressivity test | can skilled perturbation reach different stable outcomes? | users can intentionally sculpt outcomes |

## 10. Current Risks

| Risk | Why it matters |
|------|----------------|
| Too many overloaded meanings for `gravity` | semantic charge, progression stat, and physical force should not all be one value |
| Multiple incompatible state ladders | will create confusion and ad hoc exceptions |
| `Resonai` is important but still undefined computationally | system may lack a true target object for composition |
| Shells are vivid fictionally but weak mathematically | beautiful lore can hide a non-composable engine |
| Perturbation modes are not unified | each new mechanic may require bespoke logic |
| 2D field prototype may hide dimensional assumptions | what works in 2D may not generalize to shell/manifold logic |
| Aggregate structures are named but not measurable | impossible to test power/expression cleanly |

## 11. Highest-Value Blanks

If we fill only a few blanks next, these likely matter most:

| Priority | Blank | Why |
|----------|-------|-----|
| 1 | canonical `PerturbationEvent` schema | proves or disproves composability |
| 2 | computational definition of `Resonai` | gives the system targets and stable outputs |
| 3 | particle update schema with shell affinity | bridges field sim and element system |
| 4 | separation of `gravity`, `mass`, `pressure`, `certainty`, `resonance` | reduces conceptual mud |
| 5 | aggregate/constellation detection rules | makes emergence inspectable instead of poetic-only |

## 12. Suggested Next Spec Passes

These would each deserve their own table-heavy worksheet:

1. `PerturbationEvent` spec
2. `Particle` schema and update loop
3. `Resonai` definition and stability criteria
4. shell transition / element interaction matrix
5. aggregate detection and naming rules

## Appendix A: Minimal Candidate Schemas

These are not final. They are just concrete enough to react to.

### `PerturbationEvent`

| Field | Type | Meaning |
|-------|------|---------|
| `id` | string | unique event id |
| `sourceType` | enum | `entity`, `operator`, `system`, `text`, `collision` |
| `mode` | enum | `pulse`, `rod`, `inject`, `place`, `couple`, `flip`, `breathe` |
| `position` | vector or null | local origin if spatial |
| `direction` | vector or null | for rods/cones/aimed effects |
| `magnitude` | scalar | effect strength |
| `spectrum` | vector or null | element/frequency distribution |
| `duration` | scalar | event lifetime |
| `falloff` | enum/params | attenuation model |
| `tick` | int | when event occurs |

### `Particle`

| Field | Type | Meaning |
|-------|------|---------|
| `id` | string | particle identity |
| `position` | vector | current location |
| `velocity` | vector | current motion |
| `mass` | scalar | inertia / accumulation |
| `spin` | `-1 | 1` | binary orientation |
| `weights` | `float[8]` | shell affinities |
| `homeShell` | int | dominant shell |
| `certainty` | float | lock-in of current configuration |
| `pressure` | float | local gradient stress |
| `breathScale` | float | local oscillation response |
| `trail` | ring buffer | visual memory |

### `Resonai`

| Field | Type | Meaning |
|-------|------|---------|
| `id` | string | stable pattern id |
| `signature` | `float[8]` | target shell distribution |
| `stability` | float | persistence under perturbation |
| `tolerance` | float | acceptable variance |
| `geometryTag` | string | optional visual/structural family |
| `name` | string or null | human label |

