"""
Parse ECDSA signature bytes into (r, s) for Bitcoin-style analysis.

Supports:
- Raw 64-byte: r (32 bytes big-endian) || s (32 bytes big-endian).
- DER (ASN.1): 0x30 [len] 0x02 [r_len] r 0x02 [s_len] s.
"""

from __future__ import annotations


def _parse_der_integer(data: bytes, offset: int) -> tuple[int, int] | None:
    """Parse DER INTEGER at offset. Returns (value, next_offset) or None."""
    if offset + 2 > len(data) or data[offset] != 0x02:
        return None
    length = data[offset + 1]
    start = offset + 2
    end = start + length
    if end > len(data):
        return None
    chunk = data[start:end]
    if not chunk:
        return None
    if chunk[0] == 0x00 and len(chunk) > 1 and (chunk[1] & 0x80):
        chunk = chunk[1:]
    return (int.from_bytes(chunk, "big"), end)


def parse_signature(signature_bytes: bytes, order: int | None = None) -> tuple[int, int] | None:
    """
    Parse ECDSA signature bytes into (r, s).
    - 64 bytes: raw r||s big-endian.
    - Else: DER SEQUENCE { INTEGER r, INTEGER s }.
    If order is provided, r and s are reduced mod order. Returns None on failure.
    """
    if not signature_bytes:
        return None
    data = bytes(signature_bytes)

    if len(data) == 64:
        r = int.from_bytes(data[:32], "big")
        s = int.from_bytes(data[32:64], "big")
    else:
        if len(data) < 8 or data[0] != 0x30:
            return None
        seq_len = data[1]
        if data[1] & 0x80:
            n_len = data[1] & 0x7F
            if 2 + n_len > len(data):
                return None
            seq_len = int.from_bytes(data[2 : 2 + n_len], "big")
            offset = 2 + n_len
        else:
            offset = 2
        if offset + seq_len > len(data):
            return None
        pr = _parse_der_integer(data, offset)
        if pr is None:
            return None
        r, offset = pr
        ps = _parse_der_integer(data, offset)
        if ps is None:
            return None
        s, _ = ps

    if order is not None and order > 0:
        r = r % order
        s = s % order
    return (r, s)


def signature_to_raw_64(r: int, s: int) -> bytes:
    """Encode (r, s) as 64-byte raw: 32-byte r || 32-byte s big-endian."""
    return r.to_bytes(32, "big") + s.to_bytes(32, "big")
