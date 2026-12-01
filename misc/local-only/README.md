# Local-only vault

This folder exists on the development machine but its contents are ignored by
Git. It holds material that cannot safely or usefully be published in the
Sphera source repository.

Current groups:

- `Vita/` — ROMs, emulator payloads, duplicated media, personal documents, and
  older working notes. Some filenames contain credentials or recovery data.
- `byte.txt/` — a large HorizonXI installation, installers, browser payloads,
  media, and a mixed legacy working archive.
- `checkouts/MGC.app/` — an independent clean Git checkout whose source of
  truth is `https://github.com/dickdangle/MGC.app`.
- `tools/mGBA-0.10.5-win32/` — third-party emulator binaries.
- `packages/Goose-Life-Sim.zip` — the original oversized Replit/Git archive.
  Its useful source tree was recovered to `../toys/goose-life-sim/`.

These files were not deleted. They were moved under one explicit local vault so
that `git status` describes the publishable Sphera project instead of local
software and private storage.
