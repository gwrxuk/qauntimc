"""Tests for quantum module (Shor threat and simulator helpers)."""

import pytest


def test_shor_threat_summary_is_non_empty():
    from src.quantum import shor_threat_summary
    s = shor_threat_summary()
    assert isinstance(s, str)
    assert "Shor" in s or "quantum" in s.lower()
    assert "ECDSA" in s or "discrete" in s.lower()


def test_estimate_qubits_for_secp256k1():
    from src.quantum import estimate_qubits_for_secp256k1
    d = estimate_qubits_for_secp256k1()
    assert d["curve_bits"] == 256
    assert "qubits" in str(d).lower() or "million" in str(d).lower()


def test_demo_superposition_returns_string():
    from src.quantum import demo_superposition
    s = demo_superposition()
    assert isinstance(s, str)
    assert len(s) > 0
