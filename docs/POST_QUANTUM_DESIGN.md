# Post-Quantum Design for Private Key Protection

## Goal

Design cryptography that keeps **private keys** and **signatures** secure even when an attacker has a large-scale quantum computer (e.g. capable of running Shor’s algorithm).

## Main Approaches

### 1. Lattice-based

- **ML-KEM (Kyber):** NIST-standardized key encapsulation (key agreement / encryption).
- **ML-DSA (Dilithium):** NIST-standardized digital signature.
- **Pros:** Good performance and key/signature sizes. **Cons:** Security relies on hardness of lattice problems.

### 2. Hash-based

- **SLH-DSA (SPHINCS+):** NIST-standardized signature based on hash functions.
- **Pros:** Minimal assumptions (hash security). **Cons:** Larger signatures and slower.

### 3. Hybrid Design

- Combine **classical (e.g. ECDSA)** with **post-quantum (e.g. ML-DSA)**.
- Verify both during transition; later drop classical when ecosystem supports PQC-only.

## Design Principles for Protecting the Private Key

1. **Use standardized PQC:** Prefer NIST PQC or other well-vetted schemes.
2. **Larger keys/signatures:** PQC often has bigger sizes than ECDSA; protocols and storage must account for this.
3. **Secure storage:** Keep private key material in a secure enclave or HSM; expose only public keys and signatures.
4. **Migration path:** Define new address types and script rules that commit to PQC public keys and verify PQC signatures.

## Bitcoin-Style Systems

- **New address types:** Encode PQC public keys (and possibly hybrid ECDSA + PQC).
- **Consensus rules:** Add signature verification for PQC (e.g. ML-DSA) or hybrid.
- **Key encapsulation:** Use ML-KEM (or hybrid) for any encrypted key transport or storage.

## References

- NIST FIPS 203 (ML-KEM), 204 (ML-DSA), 205 (SLH-DSA).
- NIST PQC Project: https://csrc.nist.gov/projects/post-quantum-cryptography
