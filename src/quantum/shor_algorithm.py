"""
Educational model of Shor's algorithm and its relevance to ECDSA.

Shor's algorithm (on a large fault-tolerant quantum computer) can solve:
- Integer factorization → breaks RSA
- Discrete logarithm (incl. elliptic curve) → breaks ECDSA

This module provides conceptual explanations and small-scale simulations
for study. It does NOT implement a full Shor attack on real keys.
"""

from __future__ import annotations


def shor_threat_summary() -> str:
    """
    Summary of how Shor's algorithm threatens Bitcoin's ECDSA.
    """
    return """
    Bitcoin uses ECDSA over the curve secp256k1. The security relies on the
    hardness of the Elliptic Curve Discrete Logarithm Problem (ECDLP):
    given public key Q = d*G, finding private key d is infeasible classically.

    Shor's algorithm (quantum) solves the discrete log in polynomial time.
    So a sufficiently large quantum computer could:
      1. From a single public key (address): compute d, steal funds.
      2. From a signed transaction: in some cases recover nonce/partial key.

    Current quantum computers are too small/noisy to run Shor on secp256k1
    (would need millions of qubits). This is a future threat, not current.
    """


def ecdlp_to_period_finding() -> str:
    """
    How ECDLP is reduced to period finding (quantum subroutine).
    """
    return """
    Shor for discrete log works by reducing ECDLP to a period-finding problem
    on the quantum computer. The quantum subroutine (QFT + modular exponentiation)
    finds the period; then classical post-processing recovers the discrete log.

    Key point: the number of qubits and gates scales with the bit size of the
    elliptic curve order. For secp256k1 (256-bit), this is far beyond current
    and near-term quantum hardware.
    """


def estimate_qubits_for_secp256k1() -> dict:
    """
    Rough estimates for running Shor's algorithm on secp256k1.
    (References: various papers on resource estimates.)
    """
    return {
        "curve_bits": 256,
        "estimated_qubits": "~20 million (fault-tolerant, surface code)",
        "note": "Current largest public machines are ~1000 qubits. Gap is huge.",
        "reference": "Roetteler et al., NIST / Microsoft estimates",
    }
