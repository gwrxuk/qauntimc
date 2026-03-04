#!/usr/bin/env python3
"""
Reproducible experimental benchmarks for the qauntimc attack pipeline.

Outputs:
- results/experimental_results.json
"""

from __future__ import annotations

import json
import random
import statistics
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from ecdsa import SECP256k1

from src.bitcoin import (
    generate_key_pair,
    parse_signature,
    recover_private_key_from_signature_bytes,
    sign_with_fixed_nonce,
    signature_to_raw_64,
)
from src.quantum import decrypt_bitcoin_signature_attack, estimate_qubits_for_secp256k1

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "results"
OUT_FILE = OUT_DIR / "experimental_results.json"


@dataclass
class TimingStats:
    count: int
    mean_ms: float
    stdev_ms: float
    p50_ms: float
    p95_ms: float
    min_ms: float
    max_ms: float


def _timing_stats(samples: list[float]) -> TimingStats:
    ms = [s * 1000.0 for s in samples]
    ms_sorted = sorted(ms)
    count = len(ms_sorted)
    p50 = ms_sorted[int(0.50 * (count - 1))]
    p95 = ms_sorted[int(0.95 * (count - 1))]
    return TimingStats(
        count=count,
        mean_ms=round(statistics.mean(ms_sorted), 6),
        stdev_ms=round(statistics.pstdev(ms_sorted), 6),
        p50_ms=round(p50, 6),
        p95_ms=round(p95, 6),
        min_ms=round(ms_sorted[0], 6),
        max_ms=round(ms_sorted[-1], 6),
    )


def _der_encode_int(x: int) -> bytes:
    raw = x.to_bytes((x.bit_length() + 7) // 8 or 1, "big")
    if raw[0] & 0x80:
        raw = b"\x00" + raw
    return b"\x02" + bytes([len(raw)]) + raw


def der_encode_signature(r: int, s: int) -> bytes:
    body = _der_encode_int(r) + _der_encode_int(s)
    return b"\x30" + bytes([len(body)]) + body


def run_benchmarks(trials: int = 500, parse_loops: int = 20000) -> dict:
    random.seed(20260304)
    n = SECP256k1.order

    raw_recovery_lat = []
    der_recovery_lat = []
    decrypt_iface_lat = []
    parse_raw_lat = []
    parse_der_lat = []

    raw_success = 0
    der_success = 0
    decrypt_success = 0

    non_reuse_expected_failures = 0
    malformed_expected_failures = 0

    pair = generate_key_pair()
    if pair is None:
        raise RuntimeError("Failed to generate key pair")
    priv, _ = pair
    k0 = random.randrange(1, n)
    msg_a, msg_b = b"parse baseline A", b"parse baseline B"
    sig_a = sign_with_fixed_nonce(priv, msg_a, k0)
    sig_b = sign_with_fixed_nonce(priv, msg_b, k0)
    if sig_a is None or sig_b is None:
        raise RuntimeError("Failed to produce baseline signatures")

    base_r, base_s = sig_a
    raw_sig = signature_to_raw_64(base_r, base_s)
    der_sig = der_encode_signature(base_r, base_s)

    for _ in range(parse_loops):
        t0 = time.perf_counter()
        out_raw = parse_signature(raw_sig)
        parse_raw_lat.append(time.perf_counter() - t0)
        if out_raw is None:
            raise RuntimeError("Raw parser returned None on valid data")

        t1 = time.perf_counter()
        out_der = parse_signature(der_sig)
        parse_der_lat.append(time.perf_counter() - t1)
        if out_der is None:
            raise RuntimeError("DER parser returned None on valid data")

    for i in range(trials):
        pair_i = generate_key_pair()
        if pair_i is None:
            raise RuntimeError("Failed to generate key pair in trial")
        priv_i, _ = pair_i

        msg1 = f"trial-{i}-message-1".encode()
        msg2 = f"trial-{i}-message-2".encode()

        k_reused = random.randrange(1, n)
        sig1 = sign_with_fixed_nonce(priv_i, msg1, k_reused)
        sig2 = sign_with_fixed_nonce(priv_i, msg2, k_reused)
        if sig1 is None or sig2 is None:
            continue
        r, s1 = sig1
        _, s2 = sig2

        raw1 = signature_to_raw_64(r, s1)
        raw2 = signature_to_raw_64(r, s2)
        der1 = der_encode_signature(r, s1)
        der2 = der_encode_signature(r, s2)

        t2 = time.perf_counter()
        rec_raw = recover_private_key_from_signature_bytes(msg1, raw1, msg2, raw2)
        raw_recovery_lat.append(time.perf_counter() - t2)
        if rec_raw == priv_i:
            raw_success += 1

        t3 = time.perf_counter()
        rec_der = recover_private_key_from_signature_bytes(msg1, der1, msg2, der2)
        der_recovery_lat.append(time.perf_counter() - t3)
        if rec_der == priv_i:
            der_success += 1

        t4 = time.perf_counter()
        out = decrypt_bitcoin_signature_attack(
            message1=msg1,
            signature1_bytes=raw1,
            message2=msg2,
            signature2_bytes=raw2,
        )
        decrypt_iface_lat.append(time.perf_counter() - t4)
        if out.get("success") and out.get("private_key_recovered") == priv_i:
            decrypt_success += 1

        k1 = random.randrange(1, n)
        k2 = random.randrange(1, n)
        if k1 == k2:
            k2 = (k2 + 1) % n or 1
        sig_a_i = sign_with_fixed_nonce(priv_i, msg1 + b"x", k1)
        sig_b_i = sign_with_fixed_nonce(priv_i, msg2 + b"y", k2)
        if sig_a_i and sig_b_i:
            r_a, s_a = sig_a_i
            r_b, s_b = sig_b_i
            raw_a = signature_to_raw_64(r_a, s_a)
            raw_b = signature_to_raw_64(r_b, s_b)
            fail_out = recover_private_key_from_signature_bytes(msg1, raw_a, msg2, raw_b)
            if fail_out is None:
                non_reuse_expected_failures += 1

        malformed = raw1[:16]
        malformed_out = recover_private_key_from_signature_bytes(msg1, malformed, msg2, raw2)
        if malformed_out is None:
            malformed_expected_failures += 1

    quantum_estimate = estimate_qubits_for_secp256k1()
    quantum_summary = decrypt_bitcoin_signature_attack(use_quantum_simulation=True)

    return {
        "environment": {
            "execution": "docker compose run --rm test python benchmark_experiments.py",
            "seed": 20260304,
            "trials": trials,
            "parse_loops": parse_loops,
        },
        "classical_recovery": {
            "raw64": {
                "successes": raw_success,
                "total": trials,
                "success_rate": round(raw_success / trials, 6),
                "latency": asdict(_timing_stats(raw_recovery_lat)),
            },
            "der": {
                "successes": der_success,
                "total": trials,
                "success_rate": round(der_success / trials, 6),
                "latency": asdict(_timing_stats(der_recovery_lat)),
            },
            "decrypt_interface_raw64": {
                "successes": decrypt_success,
                "total": trials,
                "success_rate": round(decrypt_success / trials, 6),
                "latency": asdict(_timing_stats(decrypt_iface_lat)),
            },
        },
        "negative_controls": {
            "non_reuse_expected_failures": non_reuse_expected_failures,
            "non_reuse_trials": trials,
            "non_reuse_failure_rate": round(non_reuse_expected_failures / trials, 6),
            "malformed_expected_failures": malformed_expected_failures,
            "malformed_trials": trials,
            "malformed_failure_rate": round(malformed_expected_failures / trials, 6),
        },
        "signature_parsing_performance": {
            "raw64": asdict(_timing_stats(parse_raw_lat)),
            "der": asdict(_timing_stats(parse_der_lat)),
        },
        "quantum_path": {
            "resource_estimate": quantum_estimate,
            "toy_simulation_used": "toy_simulation" in quantum_summary.get("details", {}),
            "toy_simulation": quantum_summary.get("details", {}).get("toy_simulation", {}),
        },
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    result = run_benchmarks()
    OUT_FILE.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"\nWrote results to: {OUT_FILE}")


if __name__ == "__main__":
    main()
