#!/usr/bin/env python3
"""
Run the full analysis: Shor threat, Bitcoin ECDSA demo, and post-quantum overview.
Output is printed to stdout and written to analysis_report.txt.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

# Ensure project root is on path
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main():
    out_lines = [
        "Quantum Communications & Bitcoin Cryptography — Analysis Report",
        f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC",
        "",
    ]

    # Shor threat
    out_lines.append("=" * 60)
    out_lines.append("SHOR THREAT SUMMARY")
    out_lines.append("=" * 60)
    try:
        from src.quantum import shor_threat_summary, estimate_qubits_for_secp256k1
        out_lines.append(shor_threat_summary().strip())
        out_lines.append("")
        out_lines.append("Resource estimate: " + json.dumps(estimate_qubits_for_secp256k1(), indent=2))
    except Exception as e:
        out_lines.append(f"[Error: {e}]")
    out_lines.append("")

    # Bitcoin ECDSA demo
    out_lines.append("=" * 60)
    out_lines.append("BITCOIN ECDSA DEMO")
    out_lines.append("=" * 60)
    try:
        from src.bitcoin import demo_sign_and_verify
        result = demo_sign_and_verify()
        out_lines.append(json.dumps(result, indent=2, default=str))
    except Exception as e:
        out_lines.append(f"[Error: {e}]")
    out_lines.append("")

    # Post-quantum overview
    out_lines.append("=" * 60)
    out_lines.append("POST-QUANTUM SCHEME OVERVIEW")
    out_lines.append("=" * 60)
    try:
        from src.post_quantum import get_scheme_overview
        out_lines.append(json.dumps(get_scheme_overview(), indent=2))
    except Exception as e:
        out_lines.append(f"[Error: {e}]")
    out_lines.append("")

    # Quantum superposition demo
    out_lines.append("=" * 60)
    out_lines.append("QUANTUM SUPERPOSITION DEMO (Qiskit)")
    out_lines.append("=" * 60)
    try:
        from src.quantum import demo_superposition
        out_lines.append(demo_superposition())
    except Exception as e:
        out_lines.append(f"[Error: {e}]")
    out_lines.append("")

    # Signature threat overview
    out_lines.append("=" * 60)
    out_lines.append("SIGNATURE THREAT OVERVIEW (Bitcoin)")
    out_lines.append("=" * 60)
    try:
        from src.bitcoin import signature_threat_overview
        out_lines.append(signature_threat_overview().strip())
    except Exception as e:
        out_lines.append(f"[Error: {e}]")
    out_lines.append("")

    # Lattice basics
    out_lines.append("=" * 60)
    out_lines.append("LATTICE BASICS (post-quantum)")
    out_lines.append("=" * 60)
    try:
        from src.post_quantum import lattice_basics
        out_lines.append(lattice_basics().strip())
    except Exception as e:
        out_lines.append(f"[Error: {e}]")

    text = "\n".join(out_lines)
    print(text)

    report_path = ROOT / "analysis_report.txt"
    report_path.write_text(text, encoding="utf-8")
    print(f"\nReport written to: {report_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
