# Bitcoin ECDSA (secp256k1)

## Role in Bitcoin

- **Key pair:** Private key \(d\) (256-bit scalar), public key \(Q = d \cdot G\) on the curve secp256k1.
- **Signatures:** ECDSA with a **per-signature random nonce** \(k\). A signature is \((r, s)\) where \(r\) and \(s\) depend on the message, the private key, and \(k\).

## Curve: secp256k1

- Same curve as Ethereum.
- 256-bit order; security level ~128 bits classically.
- Generator \(G\); curve order \(n\). Public key: \(Q = d \cdot G \bmod n\).

## Classical Threats (Besides Quantum)

1. **Nonce reuse:** If the same \(k\) is used for two different messages, the private key can be recovered with simple algebra.
2. **Weak/leaked nonce:** Same outcome; never use low entropy or predictable \(k\).
3. **Side channels:** Implementation bugs (e.g. timing, power) can leak \(d\) or \(k\).

## Why Quantum Is Different

- **Classically:** Recovering \(d\) from \(Q\) requires solving ECDLP → believed exponential.
- **With Shor:** ECDLP is solved in polynomial time on a large quantum computer, so \(d\) can be recovered from \(Q\) alone. No nonce reuse needed.

## Best Practices (Classical + Preparing for Quantum)

- Use a **cryptographically secure random** nonce for every signature.
- **Do not reuse** addresses; assume the public key is public after first spend.
- Prefer **new addresses** for new receives.
- Plan for **post-quantum** alternatives (see POST_QUANTUM_DESIGN.md).
