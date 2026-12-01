# Spherai Interface

The canonical browser surface is `spherai.kernel.html`.

## Audio rig

`sphera.audio.rig.js` is the shared Web Audio layer for the Spherai surface. It turns the audio architecture into a working contract:

- state drives a quiet three-voice body (`blind`, `sighted`, `resonant`, `hatched`)
- field breath and resonance continuously shape pitch, filter, and amplitude
- pointer position pans operator cues left and right
- system transitions use the documented core notes (A4 online, G4 checkpoint, C#5 sighted, E5→A4 spawn, E2 error)
- frogs have their own throttled creature bus
- a dynamics compressor protects the master output
- audio starts only after a user gesture and fades when the page is hidden
- a master output control calibrates from 0–35% and remembers the local setting
- stereo cue blooms and a living tether light make the audio state visible without replacing it
- desktop and narrow layouts keep the control, legend, and telemetry panels from overlapping
- quieting the rig leaves intentional silence rather than destroying simulation state

### Kernel controls

- `Wake Audio` / `Quiet Audio` controls the whole rig
- `Wake Frogs` / `Mute Frogs` controls only the creature chorus; waking frogs also wakes the master rig
- `Output` adjusts and saves the master level locally
- `A` toggles the rig
- `M` toggles frogs

### Reuse

Load the rig before an application script:

```html
<script src="./sphera.audio.rig.js"></script>
```

Then create one instance and update it from the application state loop:

```js
const audioRig = new SpheraAudioRig({ masterVolume: 0.18 });
await audioRig.start(); // call from a user gesture
audioRig.updateField({ state: "sighted", breath: 0.6, resonance: 1.2 });
audioRig.operatorCue("vortex_cw", 0.8, 0.7);
audioRig.cue("checkpoint");
```

The public surface is `start`, `stop`, `toggle`, `setVolume`, `updateField`, `cue`, `operatorCue`, `frog`, `status`, and `destroy`.

## Chain primitives

`chain-primitives/` extends the instrument model on chain: an ERC-6551 account controlled by ERC-721 or a singleton ERC-1155 ID, a fully on-chain ERC-1155 primitive store, and a Solana PDA analogue for SPL Token and Token-2022 mints. Its README records the exact compatibility and security boundaries.
