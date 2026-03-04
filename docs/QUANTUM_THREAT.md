# Quantum Threat to Bitcoin Cryptography

## Summary

Bitcoin’s security relies on **ECDSA** over the curve **secp256k1**. That security assumes the **Elliptic Curve Discrete Logarithm Problem (ECDLP)** is hard: given public key \(Q = d \cdot G\), an adversary cannot feasibly recover the private key \(d\).

**Shor’s algorithm** (on a large, fault-tolerant quantum computer) would solve the discrete logarithm in polynomial time. So in a world with such a machine:

- **From a public key (address):** an attacker could compute the private key and steal funds.
- **From a signed transaction:** the public key is revealed when you spend; after that, the same quantum attack applies.

## What Shor’s Algorithm Does

- **Integer factorization** → breaks **RSA**.
- **Discrete logarithm** (in finite fields and on elliptic curves) → breaks **ECDSA** and **Diffie–Hellman**.

The quantum part reduces the problem to **period finding** (via the Quantum Fourier Transform). The rest is classical. The catch: the number of qubits and gates scales with the problem size. For **secp256k1** (256-bit), estimates are on the order of **millions of qubits** with error correction. Current public quantum computers are far smaller.

## Implications for Bitcoin

1. **Address reuse:** Once you spend from an address, the public key is on the blockchain. A future quantum computer could target that key. Avoid reusing addresses.
2. **Unspent outputs:** If the public key was never revealed (e.g. Pay-to-PubKey-Hash and you never spent), the attacker would need to break the hash first, then run Shor on the public key. So “don’t reuse” and “don’t expose pubkey until spend” help.
3. **Timeline:** This is a **future** threat. No current machine can run Shor at the scale needed for secp256k1.

## References

- NIST Post-Quantum Cryptography project.
- Resource estimates: Roetteler et al., Microsoft/NIST reports on quantum resource estimates.
