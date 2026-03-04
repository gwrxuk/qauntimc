"""Tests for Bitcoin ECDSA models and signature analysis."""

import pytest


def test_get_curve_params():
    from src.bitcoin import get_curve_params
    p = get_curve_params()
    if "error" in p:
        pytest.skip("ecdsa not installed")
    assert p.get("name") == "secp256k1"
    assert p.get("bits") == 256


def test_generate_key_pair_and_sign_verify():
    from src.bitcoin import generate_key_pair, sign_message, verify_signature, ECDSA_AVAILABLE
    if not ECDSA_AVAILABLE:
        pytest.skip("ecdsa not installed")
    priv, pub = generate_key_pair()
    assert isinstance(priv, bytes) and isinstance(pub, bytes)
    msg = b"test message"
    sig = sign_message(priv, msg)
    assert sig is not None
    assert verify_signature(pub, msg, sig) is True
    assert verify_signature(pub, b"wrong", sig) is False


def test_demo_sign_and_verify():
    from src.bitcoin import demo_sign_and_verify
    out = demo_sign_and_verify()
    assert isinstance(out, dict)
    if "error" not in out:
        assert out.get("verified") is True
        assert "signature_hex" in out


def test_parse_signature_raw_64():
    from src.bitcoin import parse_signature, signature_to_raw_64
    r, s = 0x12345678, 0xABCDEF00
    raw = signature_to_raw_64(r, s)
    assert len(raw) == 64
    parsed = parse_signature(raw)
    assert parsed == (r, s)


def test_parse_signature_der():
    from src.bitcoin import parse_signature
    # Minimal DER: 30 06 02 01 01 02 01 02 -> r=1, s=2
    der = bytes([0x30, 0x06, 0x02, 0x01, 0x01, 0x02, 0x01, 0x02])
    parsed = parse_signature(der)
    assert parsed == (1, 2)


def test_recover_from_signature_bytes_and_decrypt_attack():
    from src.bitcoin import (
        generate_key_pair,
        sign_with_fixed_nonce,
        recover_private_key_from_signature_bytes,
        signature_to_raw_64,
    )
    from src.quantum import decrypt_bitcoin_signature_attack
    import random

    try:
        from ecdsa import SECP256k1
    except ImportError:
        pytest.skip("ecdsa not installed")

    priv, _ = generate_key_pair()
    k = random.randrange(1, SECP256k1.order)
    m1, m2 = b"attack demo msg 1", b"attack demo msg 2"
    sig1 = sign_with_fixed_nonce(priv, m1, k)
    sig2 = sign_with_fixed_nonce(priv, m2, k)
    assert sig1 is not None and sig2 is not None
    r, s1 = sig1
    _, s2 = sig2
    raw1 = signature_to_raw_64(r, s1)
    raw2 = signature_to_raw_64(r, s2)

    recovered = recover_private_key_from_signature_bytes(m1, raw1, m2, raw2)
    assert recovered is not None and recovered == priv

    out = decrypt_bitcoin_signature_attack(
        message1=m1, signature1_bytes=raw1,
        message2=m2, signature2_bytes=raw2,
    )
    assert out["success"] is True
    assert out["attack_type"] == "classical_nonce_reuse"
    assert out["private_key_recovered"] == priv
