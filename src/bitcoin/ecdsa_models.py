"""
Bitcoin ECDSA curve and key model (secp256k1).

This module provides the curve parameters and key generation / verification
concepts used in Bitcoin. For study only — do not use for real key storage.
"""

from __future__ import annotations

# Bitcoin uses secp256k1 (same as Ethereum). We use the ecdsa library.
try:
    from ecdsa import SECP256k1, SigningKey, VerifyingKey
    from ecdsa.util import randrange
    ECDSA_AVAILABLE = True
except ImportError:
    ECDSA_AVAILABLE = False
    SECP256k1 = None


def get_curve_params() -> dict:
    """Return secp256k1 parameters (for documentation and study)."""
    if not ECDSA_AVAILABLE:
        return {"error": "ecdsa not installed"}
    curve = SECP256k1.curve
    return {
        "name": "secp256k1",
        "p": curve.p(),
        "order_n": SECP256k1.order,
        "generator": curve.generator(),
        "bits": SECP256k1.baselen * 8,
    }


def generate_key_pair() -> tuple[bytes, bytes] | None:
    """
    Generate a random ECDSA key pair on secp256k1.
    Returns (private_key_bytes, public_key_bytes) or None if ecdsa not available.
    """
    if not ECDSA_AVAILABLE:
        return None
    sk = SigningKey.generate(curve=SECP256k1)
    vk = sk.get_verifying_key()
    return sk.to_string(), vk.to_string()


def sign_message(private_key_bytes: bytes, message: bytes) -> bytes | None:
    """Sign a message with the given private key. Returns signature bytes or None."""
    if not ECDSA_AVAILABLE:
        return None
    sk = SigningKey.from_string(private_key_bytes, curve=SECP256k1)
    return sk.sign(message)


def verify_signature(public_key_bytes: bytes, message: bytes, signature: bytes) -> bool:
    """Verify an ECDSA signature."""
    if not ECDSA_AVAILABLE:
        return False
    try:
        vk = VerifyingKey.from_string(public_key_bytes, curve=SECP256k1)
        vk.verify(signature, message)
        return True
    except Exception:
        return False
