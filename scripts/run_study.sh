#!/usr/bin/env bash
# Run a quick study: print threat summary, ECDSA demo, and PQC overview
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"
export PYTHONPATH="$PROJECT_ROOT:$PYTHONPATH"
echo "=== Shor threat summary ==="
python -c "
from src.quantum import shor_threat_summary, estimate_qubits_for_secp256k1
print(shor_threat_summary())
print('Estimate:', estimate_qubits_for_secp256k1())
"
echo ""
echo "=== Bitcoin ECDSA demo ==="
python -c "
from src.bitcoin import demo_sign_and_verify
import json
print(json.dumps(demo_sign_and_verify(), indent=2))
"
echo ""
echo "=== Post-quantum scheme overview ==="
python -c "
from src.post_quantum import get_scheme_overview
import json
print(json.dumps(get_scheme_overview(), indent=2))
"
