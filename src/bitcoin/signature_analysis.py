"""
Bitcoin signature analysis for study.

How signatures expose information: with one or more ECDSA signatures and
known structure, theoretical attacks (and quantum attacks) can target
the private key. This module describes the threat and provides
non-sensitive analysis helpers.
"""

from __future__ import annotations

from .ecdsa_models import (
    ECDSA_AVAILABLE,
    generate_key_pair,
    sign_message,
    verify_signature,
    get_curve_params,
)


def signature_threat_overview() -> str:
    """
    How Bitcoin signatures relate to private key recovery (classical and quantum).
    """
    return """
    Bitcoin ECDSA signatures use a per-signature random nonce k. If:
      - k is reused for two different messages → private key can be recovered (classical).
      - k is leaked or weak → private key can be recovered (classical).
    With a powerful quantum computer, Shor's algorithm could recover the private key
    from the public key alone (no signature needed), so address reuse is especially
    dangerous in a post-quantum world.

    Best practice: never reuse addresses; assume public keys become known when spent.
    """


def demo_sign_and_verify() -> dict | None:
    """
    Generate a key pair, sign a message, and verify. For study only.
    """
    if not ECDSA_AVAILABLE:
        return {"error": "ecdsa not installed"}
    priv, pub = generate_key_pair()
    msg = b"study message: Bitcoin ECDSA"
    sig = sign_message(priv, msg)
    ok = verify_signature(pub, msg, sig)
    return {
        "message": msg.decode(),
        "signature_hex": sig.hex() if sig else None,
        "verified": ok,
        "curve_params": get_curve_params(),
    }
