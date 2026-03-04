"""
ECDSA private key recovery from nonce reuse (classical attack).

If the same nonce k is used for two different messages, the private key can be
recovered with simple algebra. For study only — demonstrates why nonce reuse is fatal.
"""

from __future__ import annotations

import hashlib

try:
    from ecdsa import SECP256k1, SigningKey
    ECDSA_AVAILABLE = True
except ImportError:
    ECDSA_AVAILABLE = False
    SECP256k1 = None

from .signature_parsing import parse_signature


def _hash_message_to_z(message: bytes, order: int) -> int:
    """Bitcoin-style: SHA256(message) as integer mod order."""
    h = hashlib.sha256(message).digest()
    z = int.from_bytes(h, "big")
    return z % order


def sign_with_fixed_nonce(
    private_key_bytes: bytes,
    message: bytes,
    nonce_k: int,
) -> tuple[int, int] | None:
    """
    ECDSA sign with a fixed nonce k (INSECURE — for attack demo only).
    Returns (r, s) or None.
    """
    if not ECDSA_AVAILABLE:
        return None
    n = SECP256k1.order
    G = SECP256k1.generator
    sk = SigningKey.from_string(private_key_bytes, curve=SECP256k1)
    d = sk.privkey.secret_multiplier
    z = _hash_message_to_z(message, n)
    point = nonce_k * G
    r = point.x() % n
    if r == 0:
        return None
    s = (pow(nonce_k, -1, n) * (z + r * d)) % n
    if s == 0:
        return None
    return (r, s)


def recover_private_key_from_nonce_reuse(
    message1: bytes,
    r: int,
    s1: int,
    message2: bytes,
    s2: int,
) -> bytes | None:
    """
    Recover ECDSA private key when the same nonce k was used for two signatures.
    Both signatures must have the same r. Returns private key as 32 bytes or None.
    """
    if not ECDSA_AVAILABLE:
        return None
    n = SECP256k1.order
    z1 = _hash_message_to_z(message1, n)
    z2 = _hash_message_to_z(message2, n)
    denom = (s1 - s2) % n
    if denom == 0:
        return None
    k = (z1 - z2) * pow(denom, -1, n) % n
    r_inv = pow(r, -1, n)
    d = (s1 * k - z1) * r_inv % n
    if d == 0 or d >= n:
        return None
    return d.to_bytes(32, "big")


def recover_private_key_from_signature_bytes(
    message1: bytes,
    signature1: bytes,
    message2: bytes,
    signature2: bytes,
) -> bytes | None:
    """
    Recover ECDSA private key from two message/signature pairs (nonce reuse).
    Signatures can be raw 64-byte (r||s) or DER-encoded. Both must have the same r.
    Returns private key as 32 bytes or None.
    """
    if not ECDSA_AVAILABLE:
        return None
    n = SECP256k1.order
    rs1 = parse_signature(signature1, order=n)
    rs2 = parse_signature(signature2, order=n)
    if rs1 is None or rs2 is None:
        return None
    r1, s1 = rs1
    r2, s2 = rs2
    if r1 != r2:
        return None
    return recover_private_key_from_nonce_reuse(message1, r1, s1, message2, s2)


def demo_nonce_reuse_attack() -> dict:
    """
    Full demo: generate key, sign two messages with same k, recover private key.
    """
    if not ECDSA_AVAILABLE:
        return {"error": "ecdsa not installed"}
    import random
    sk = SigningKey.generate(curve=SECP256k1)
    private_key_bytes = sk.to_string()
    vk = sk.get_verifying_key()
    public_key_bytes = vk.to_string()

    msg1 = b"first message"
    msg2 = b"second message"
    nonce_k = random.randrange(1, SECP256k1.order)

    sig1 = sign_with_fixed_nonce(private_key_bytes, msg1, nonce_k)
    sig2 = sign_with_fixed_nonce(private_key_bytes, msg2, nonce_k)
    if not sig1 or not sig2:
        return {"error": "signing failed"}
    r1, s1 = sig1
    r2, s2 = sig2
    assert r1 == r2
    r = r1

    recovered = recover_private_key_from_nonce_reuse(msg1, r, s1, msg2, s2)
    if not recovered:
        return {"error": "recovery failed"}
    match = recovered == private_key_bytes
    sk_recovered = SigningKey.from_string(recovered, curve=SECP256k1)
    pub_recovered = sk_recovered.get_verifying_key().to_string()
    return {
        "message1": msg1.decode(),
        "message2": msg2.decode(),
        "r": hex(r),
        "s1": hex(s1),
        "s2": hex(s2),
        "recovered_private_key_hex": recovered.hex(),
        "original_private_key_hex": private_key_bytes.hex(),
        "recovery_success": match,
        "recovered_public_matches_original": pub_recovered == public_key_bytes,
    }
