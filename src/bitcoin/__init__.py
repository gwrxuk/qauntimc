"""Bitcoin ECDSA and signature analysis for study."""

from .ecdsa_models import (
    get_curve_params,
    generate_key_pair,
    sign_message,
    verify_signature,
    ECDSA_AVAILABLE,
)
from .signature_analysis import signature_threat_overview, demo_sign_and_verify
from .signature_parsing import parse_signature, signature_to_raw_64
from .key_recovery import (
    recover_private_key_from_nonce_reuse,
    recover_private_key_from_signature_bytes,
    demo_nonce_reuse_attack,
    sign_with_fixed_nonce,
)

__all__ = [
    "get_curve_params",
    "generate_key_pair",
    "sign_message",
    "verify_signature",
    "ECDSA_AVAILABLE",
    "signature_threat_overview",
    "demo_sign_and_verify",
    "parse_signature",
    "signature_to_raw_64",
    "recover_private_key_from_nonce_reuse",
    "recover_private_key_from_signature_bytes",
    "demo_nonce_reuse_attack",
    "sign_with_fixed_nonce",
]
