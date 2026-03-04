# Quantum Communications & Bitcoin Cryptography Study

A Docker-based project to study how **quantum computing** threatens current Bitcoin (ECDSA) signatures and how **post-quantum cryptography** can protect private keys.

## Goals

1. **Threat model**: Understand how quantum algorithms (e.g. Shor’s) could theoretically recover a private key from a public key or from signatures.
2. **Current crypto**: Study Bitcoin’s ECDSA (secp256k1) and why it is vulnerable to large-scale quantum computers.
3. **Post-quantum design**: Explore quantum-resistant schemes (lattice-based, hash-based) to protect private keys and signatures.

## Quick Start

```bash
# From project root: /Users/junghualiu/case/a2a/qauntimc
cp .env.example .env   # optional
docker compose up --build
```

Then open Jupyter Lab at `http://localhost:8888` (use the token printed in the logs).

## Project Layout

| Path | Description |
|------|-------------|
| `src/quantum/` | Shor’s algorithm (educational), quantum simulation helpers |
| `src/bitcoin/` | ECDSA models (secp256k1), signature analysis |
| `src/post_quantum/` | Lattice-based and other quantum-resistant schemes |
| `notebooks/` | Step-by-step notebooks (Bitcoin → quantum threat → post-quantum) |
| `docs/` | Written notes on threat model, ECDSA, and post-quantum design |

## Run Tests

```bash
docker compose --profile test run test
```

## Disclaimer

This project is for **education and research** only. It does not implement attacks on live systems. Quantum attacks on ECDSA are theoretical until large, fault-tolerant quantum computers exist.
