"""
Quantum-resistant signature and key encapsulation schemes (overview).

This module summarizes scheme types and how they could protect Bitcoin-style
private keys. No full implementation — for study and design only.
"""

from __future__ import annotations

from .lattice_crypto import (
    lattice_basics,
    nist_post_quantum_standards,
    design_goals_for_private_key_protection,
)


def scheme_categories() -> dict:
    """Main families of post-quantum cryptography."""
    return {
        "lattice_based": "ML-KEM (Kyber), ML-DSA (Dilithium). Good balance of size/speed.",
        "hash_based": "SPHINCS+. Large signatures, minimal assumptions.",
        "code_based": "Classic McEliece. Large public keys, long-standing security.",
        "isogeny_based": "SIKE (deprecated), others in research. Small keys.",
    }


def migration_strategy_for_bitcoin_style() -> str:
    """
    High-level strategy to migrate from ECDSA to quantum-resistant keys.
    """
    return """
    1. Hybrid signatures: sign with both ECDSA and a PQC scheme (e.g. ML-DSA);
       verify both until ecosystem moves to PQC-only.
    2. Address format: define new address types that commit to PQC public keys
       (larger than 33-byte compressed pubkeys).
    3. Key encapsulation: for encrypted storage or channel key agreement,
       use ML-KEM (Kyber) or a hybrid KEM.
    4. Timeline: NIST standards are available now; integration and soft forks
       can start before large-scale quantum computers exist.
    """


def get_scheme_overview() -> dict:
    """Single entry point for scheme overview and design goals."""
    return {
        "categories": scheme_categories(),
        "nist_standards": nist_post_quantum_standards(),
        "design_goals": design_goals_for_private_key_protection(),
        "migration": migration_strategy_for_bitcoin_style().strip(),
    }
