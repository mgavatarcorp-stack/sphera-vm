# Miscellaneous Sphera assets

This directory is the Git-backed home for the experiments, toys, fragments,
concept notes, print artifacts, and legacy media that support Sphera but are
not part of the canonical runtime under `active/`.

## Map

- `archive/` — historical Sphera art, audio, video, and writing. Large media is
  stored with Git LFS.
- `concepts/` — raw project and protocol notes, preserved with minimal editing.
- `experiments/` — pre-alpha experiments and demonstrations. Generated Python
  environments are excluded.
- `fragments/` — loose SquidVM/RNW snippets recovered from the repository root.
- `print-pack/` — Goosefraba print-pack generator, PDFs, and rendered previews.
- `toys/goose-life-sim/` — source recovered from the Goose Life Sim archive;
  its embedded Git database, dependency cache, and generated artifacts are not
  vendored.
- `toys/web/` — standalone browser toys and historical HTML prototypes.
- `local-only/` — deliberately untracked local vault for private, third-party,
  oversized, or independently versioned material.

The canonical active modules remain in `active/`. Do not move a working module
into this folder merely because it is playful; `misc/` is for supporting and
historical material, not a quarantine for live code.

