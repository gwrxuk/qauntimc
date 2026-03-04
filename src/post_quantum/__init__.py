"""Post-quantum cryptography for key and signature protection."""

from .lattice_crypto import (
    lattice_basics,
    nist_post_quantum_standards,
    design_goals_for_private_key_protection,
)
from .quantum_resistant_schemes import (
    scheme_categories,
    migration_strategy_for_bitcoin_style,
    get_scheme_overview,
)
from .signature_protection import (
    hybrid_key_pair,
    hybrid_sign,
    hybrid_verify,
    protect_signature_from_quantum_attack,
    pqc_only_sign,
    pqc_only_verify,
    DILITHIUM_AVAILABLE,
)

__all__ = [
    "lattice_basics",
    "nist_post_quantum_standards",
    "design_goals_for_private_key_protection",
    "scheme_categories",
    "migration_strategy_for_bitcoin_style",
    "get_scheme_overview",
    "hybrid_key_pair",
    "hybrid_sign",
    "hybrid_verify",
    "protect_signature_from_quantum_attack",
    "pqc_only_sign",
    "pqc_only_verify",
    "DILITHIUM_AVAILABLE",
]
