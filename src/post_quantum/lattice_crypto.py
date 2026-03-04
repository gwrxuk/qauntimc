"""
Lattice-based cryptography concepts for post-quantum study.

Lattice problems (SVP, CVP, LWE, NTRU) are believed to be hard even for
quantum computers. NIST has standardized ML-KEM (Kyber) and ML-DSA (Dilithium).
This module outlines concepts and design goals for protecting private keys.
"""

from __future__ import annotations


def lattice_basics() -> str:
    """Short overview of lattice-based crypto and why it resists quantum attacks."""
    return """
    A lattice is a discrete additive subgroup of R^n. Hard problems include:
      - Shortest Vector Problem (SVP)
      - Closest Vector Problem (CVP)
      - Learning With Errors (LWE), Ring-LWE
      - NTRU-style problems

    These have no known polynomial-time quantum algorithm (unlike factoring and
    discrete log). So key agreement and signatures based on lattices can protect
    private keys against a future quantum adversary.
    """


def nist_post_quantum_standards() -> dict:
    """NIST PQC standardized algorithms (overview)."""
    return {
        "key_encapsulation": {
            "ML-KEM (Kyber)": "Lattice-based KEM, for hybrid encryption.",
        },
        "signatures": {
            "ML-DSA (Dilithium)": "Lattice-based signature.",
            "SLH-DSA (SPHINCS+)": "Hash-based signature.",
        },
        "use_for_bitcoin_like_systems": (
            "Replace ECDSA with a quantum-resistant signature (e.g. ML-DSA or hash-based) "
            "and use ML-KEM or similar for key encapsulation where needed."
        ),
    }


def design_goals_for_private_key_protection() -> list[str]:
    """Goals when designing post-quantum protection for private keys."""
    return [
        "Use NIST-standardized or well-vetted PQC algorithms (e.g. ML-KEM, ML-DSA).",
        "Prefer hybrid design: combine classical (ECDSA) with PQC during transition.",
        "Keep private key material in secure enclave; only expose public keys/signatures.",
        "Plan for larger keys/signatures: PQC often has bigger sizes than ECDSA.",
        "Use hash-based options (e.g. SPHINCS+) where minimal assumptions are desired.",
    ]
