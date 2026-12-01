from pathlib import Path


PAGE_W = 612
PAGE_H = 792


def esc(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def make_stream() -> bytes:
    lines = []

    def text(x: int, y: int, size: int, content: str) -> None:
        lines.append(f"BT /F1 {size} Tf 1 0 0 1 {x} {y} Tm ({esc(content)}) Tj ET")

    y = 754
    text(54, y, 18, "Sphera App Summary")
    y -= 26
    text(54, y, 12, "What it is")
    y -= 16
    text(60, y, 10, "This repo is a collection of experimental Sphera/SpherAI/SQDVM prototypes,")
    y -= 13
    text(60, y, 10, "not a single packaged product. The implemented surfaces are mostly browser-hosted")
    y -= 13
    text(60, y, 10, "interactive simulations, deterministic kernel experiments, and small TTS samples.")
    y -= 13
    text(60, y, 9, "Evidence: modules/spherai/A.alpha.1.html; modules/spherai/flat.spherai.prealpha.html;")
    y -= 12
    text(60, y, 9, "root/ledger.determinstic.kernel.html; root/Sphera.3.2.4.conf.matr.html; pre.alpha.feats/main.py")

    y -= 22
    text(54, y, 12, "Who it's for")
    y -= 16
    text(60, y, 10, "Primary persona: Not found in repo.")

    y -= 22
    text(54, y, 12, "What it does")
    bullets = [
        "Renders concentric shell/tile simulations on HTML canvas with animation loops.",
        "Provides interactive controls such as pause, flip, temperature, damping, and gravity toggles.",
        "Uses React state plus canvas rendering for audiovisual prototypes like Project Zooter.",
        "Implements deterministic kernel/VM ideas including seed, entropy, tick, clone, and glyph/export flows.",
        "Stores kernel state and ledger history in localStorage in at least one prototype.",
        "Makes optional direct browser calls to the Anthropic Messages API via a placeholder API key.",
        "Includes local Python text-to-speech samples through pyttsx3.",
    ]
    evidence = [
        "modules/spherai/preview.html; modules/spherai/sphera.pixel.html",
        "modules/spherai/sphera.pixel.html",
        "modules/spherai/A.alpha.1.html",
        "root/ledger.determinstic.kernel.html; root/Sphera.3.2.4.conf.matr.html",
        "modules/spherai/flat.spherai.prealpha.html",
        "modules/spherai/flat.spherai.prealpha.html",
        "pre.alpha.feats/main.py; pre.alpha.feats/tts_output.py",
    ]
    for item, ev in zip(bullets, evidence):
        y -= 15
        text(60, y, 10, f"- {item}")
        y -= 11
        text(72, y, 8, f"Evidence: {ev}")

    y -= 22
    text(54, y, 12, "How it works")
    y -= 16
    architecture = [
        "UI layer: standalone HTML files with inline JavaScript or React 18 + Babel from CDN.",
        "State/simulation layer: tile arrays, kernel/SQDVM classes, PRNGs, ledgers, and frame-step logic.",
        "Output layer: HTML canvas rendering, Web Audio tones, localStorage persistence, optional Anthropic fetch, and pyttsx3 scripts.",
        "Data flow: user input or commands update state; state changes drive redraws, logs/ledgers, audio, and saved snapshots.",
    ]
    arch_ev = [
        "modules/spherai/A.alpha.1.html; modules/spherai/flat.spherai.prealpha.html",
        "modules/spherai/preview.html; root/ledger.determinstic.kernel.html; root/Sphera.3.2.4.conf.matr.html",
        "modules/spherai/A.alpha.1.html; modules/spherai/flat.spherai.prealpha.html; pre.alpha.feats/main.py",
        "modules/spherai/sphera.pixel.html; modules/spherai/flat.spherai.prealpha.html; root/ledger.determinstic.kernel.html",
    ]
    for item, ev in zip(architecture, arch_ev):
        y -= 15
        text(60, y, 10, f"- {item}")
        y -= 11
        text(72, y, 8, f"Evidence: {ev}")

    y -= 22
    text(54, y, 12, "How to run")
    run_steps = [
        "Open a standalone HTML prototype in a browser. Minimal entry points: modules/spherai/A.alpha.1.html, modules/spherai/sphera.pixel.html, or root/ledger.determinstic.kernel.html.",
        "No build script, package manifest, or install file was found in repo.",
        "For the Anthropic-connected prototype, replace YOUR_API_KEY_HERE in modules/spherai/flat.spherai.prealpha.html before use.",
        "For the Python TTS demos, run python pre.alpha.feats/main.py or python pre.alpha.feats/tts_output.py; dependency install steps are Not found in repo.",
    ]
    for step in run_steps:
        y -= 15
        text(60, y, 10, f"- {step}")

    stream = "\n".join(lines).encode("latin-1", "replace")
    return stream


def build_pdf(output_path: Path) -> None:
    stream = make_stream()
    objects = []

    def add_object(data: bytes) -> int:
        objects.append(data)
        return len(objects)

    add_object(b"<< /Type /Catalog /Pages 2 0 R >>")
    add_object(b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>")
    add_object(
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_W} {PAGE_H}] "
        f"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>".encode("ascii")
    )
    add_object(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    add_object(f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream")

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for i, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{i} 0 obj\n".encode("ascii"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objects)+1}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    output_path.write_bytes(pdf)


if __name__ == "__main__":
    out = Path("sphera_app_summary.pdf")
    build_pdf(out)
    print(out.resolve())
