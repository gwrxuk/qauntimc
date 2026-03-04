"""
Bitcoin signature / key "decrypt" via Quantum Communications and Quantum Engineering.

Models how an attacker with a large-scale quantum computer could:
1. Recover the ECDSA private key from a public key (Shor's algorithm for ECDLP).
2. Recover the private key from two signatures with nonce reuse (classical, for comparison).

For study only: full Shor on secp256k1 requires millions of qubits; this module
provides the attack pipeline, resource estimates, and a small-scale period-finding
simulation to illustrate the quantum step.
"""

from __future__ import annotations

from .shor_algorithm import (
    shor_threat_summary,
    ecdlp_to_period_finding,
    estimate_qubits_for_secp256k1,
)

try:
    from ..bitcoin.key_recovery import (
        recover_private_key_from_nonce_reuse,
        recover_private_key_from_signature_bytes,
    )
    KEY_RECOVERY_AVAILABLE = True
except ImportError:
    KEY_RECOVERY_AVAILABLE = False
    recover_private_key_from_nonce_reuse = None
    recover_private_key_from_signature_bytes = None

try:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    import numpy as np
    QISKIT_AVAILABLE = True
except ImportError:
    QISKIT_AVAILABLE = False
    np = None


def quantum_attack_pipeline_summary() -> str:
    """
    End-to-end pipeline: how a quantum attacker would "decrypt" a Bitcoin key/signature.
    """
    return """
    Bitcoin Decrypt (Quantum Attack) Pipeline:
    -----------------------------------------
    1. INPUT: Public key Q (point on secp256k1), optionally ECDSA signatures (r,s).
    2. CLASSICAL BRANCH (nonce reuse):
       - If two signatures share the same r, recover nonce k then private key d (no quantum).
    3. QUANTUM BRANCH (Shor for ECDLP):
       - Given Q = d*G, reduce ECDLP to period finding on a function f(a,b).
       - Run quantum period-finding (QFT + modular exponentiation oracles).
       - Classical post-processing recovers d from the period.
    4. OUTPUT: Private key d (32 bytes) -> full control of funds.

    Current reality: Step 3 requires ~20M qubits for secp256k1; not feasible today.
    """


def decrypt_bitcoin_signature_attack(
    public_key_bytes: bytes | None = None,
    message1: bytes | None = None,
    r: int | None = None,
    s1: int | None = None,
    message2: bytes | None = None,
    s2: int | None = None,
    signature1_bytes: bytes | None = None,
    signature2_bytes: bytes | None = None,
    use_quantum_simulation: bool = False,
) -> dict:
    """
    Unified "decrypt" entry point: attempt to recover ECDSA private key.

    - If (message1, signature1_bytes, message2, signature2_bytes) are provided and
      both signatures share the same r (nonce reuse), uses classical recovery.
    - Else if (message1, r, s1, message2, s2) are provided, uses classical recovery.
    - If only public_key_bytes is provided, returns the quantum attack pipeline
      and resource estimate; optionally runs a toy period-finding simulation.

    Returns dict: attack_type, private_key_recovered, details, success.
    """
    result = {
        "attack_type": None,
        "private_key_recovered": None,
        "details": {},
        "success": False,
    }

    # Classical branch: from raw signature bytes (decrypt from Bitcoin-style signatures)
    if (
        KEY_RECOVERY_AVAILABLE
        and recover_private_key_from_signature_bytes is not None
        and message1 is not None
        and message2 is not None
        and signature1_bytes is not None
        and signature2_bytes is not None
    ):
        recovered = recover_private_key_from_signature_bytes(
            message1, signature1_bytes, message2, signature2_bytes
        )
        if recovered is not None:
            result["attack_type"] = "classical_nonce_reuse"
            result["private_key_recovered"] = recovered
            result["success"] = True
            result["details"] = {
                "method": "Parsed (r,s) from signature bytes; nonce k reused; d recovered via algebra.",
            }
            return result

    # Classical branch: from (r, s1, s2) explicitly
    if (
        KEY_RECOVERY_AVAILABLE
        and message1 is not None
        and r is not None
        and s1 is not None
        and message2 is not None
        and s2 is not None
    ):
        recovered = recover_private_key_from_nonce_reuse(message1, r, s1, message2, s2)
        if recovered is not None:
            result["attack_type"] = "classical_nonce_reuse"
            result["private_key_recovered"] = recovered
            result["success"] = True
            result["details"] = {"method": "Nonce k reused in two ECDSA signatures; d recovered via algebra."}
            return result

    if public_key_bytes is not None or (message1 is None and message2 is None):
        result["attack_type"] = "quantum_shor"
        result["details"] = {
            "pipeline": quantum_attack_pipeline_summary().strip(),
            "resource_estimate": estimate_qubits_for_secp256k1(),
            "ecdlp_reduction": ecdlp_to_period_finding().strip(),
        }
        if use_quantum_simulation and QISKIT_AVAILABLE:
            sim = run_toy_period_finding_simulation()
            result["details"]["toy_simulation"] = sim
            result["attack_type"] = "quantum_shor_simulation"
        return result

    result["details"] = {"error": "Provide (message1,r,s1,message2,s2) for classical or public_key for quantum pipeline."}
    return result


def run_toy_period_finding_simulation(modulus: int = 15, base: int = 2) -> dict:
    """
    Toy period-finding (as in Shor's algorithm). For ECDLP, the quantum step
    is analogous: period finding in a function that encodes the discrete log.
    """
    if not QISKIT_AVAILABLE or np is None:
        return {"error": "Qiskit not available", "period": None}

    def period_classical(a: int, N: int) -> int:
        for r in range(1, N):
            if pow(a, r, N) == 1:
                return r
        return 0

    r = period_classical(base, modulus)
    factors_note = ""
    if r > 0 and r % 2 == 0:
        half = pow(base, r // 2, modulus)
        if half != 1 and (half + 1) % modulus != 0:
            factors_note = f" (Shor would use r={r} to factor N={modulus} via gcd)"

    n_qubits = min(4, max(2, modulus.bit_length()))
    qc = QuantumCircuit(n_qubits)
    for i in range(n_qubits):
        qc.h(i)
    state = np.array(Statevector(qc).data)
    uniform_amplitude = 1.0 / (2 ** (n_qubits / 2))

    return {
        "modulus_N": modulus,
        "base_a": base,
        "period_r": r,
        "shor_factoring_note": factors_note or f" (r={r}; period found classically for demo)",
        "toy_circuit_qubits": n_qubits,
        "toy_superposition_amplitude": round(uniform_amplitude, 6),
        "message": "For ECDLP, Shor uses period finding in a different function encoding the discrete log.",
    }


def get_quantum_decrypt_summary() -> dict:
    """Single entry point: threat + pipeline + resources."""
    return {
        "threat_summary": shor_threat_summary().strip(),
        "pipeline": quantum_attack_pipeline_summary().strip(),
        "ecdlp_to_period": ecdlp_to_period_finding().strip(),
        "resource_estimate": estimate_qubits_for_secp256k1(),
        "classical_alternative": "Nonce reuse in two ECDSA signatures allows key recovery without quantum.",
    }
