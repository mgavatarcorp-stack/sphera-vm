const assert = require("node:assert/strict");

require("./sphera.seed.runtime.js");

const first = new globalThis.SpheraSeedRuntime({ persist: false });
const second = new globalThis.SpheraSeedRuntime({ persist: false });
const firstSquid = first.newSQUID("Dewey", 2, [0.1, 0, 0]);
const secondSquid = second.newSQUID("Dewey", 2, [0.1, 0, 0]);

assert.equal(firstSquid.hash, secondSquid.hash, "same seed and input must produce the same squid");
assert.equal(first.getState().ss, second.getState().ss, "state hashes must be reproducible");

first.reference(firstSquid);
assert.equal(first.getState().sc, 2);
assert.notEqual(first.getState().ss, second.getState().ss, "new events must advance the state hash");

const manifest = first.manifest({ name: "Dewey", shells: ["C", "D", "E"] });
assert.equal(manifest.schema, "sphera.instrument/1");
assert.deepEqual(manifest.controller.evm, ["ERC-721", "ERC-6551", "singleton ERC-1155 extension"]);
assert.equal(manifest.primitives.length, 5);

console.log("sphera.seed.runtime: deterministic smoke test passed");
