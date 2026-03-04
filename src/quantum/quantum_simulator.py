"""
Simple quantum simulation utilities for study.

Uses Qiskit for small circuits (e.g. Hadamard, CNOT, phase).
For full Shor on 256-bit curves we would need millions of qubits;
here we only demonstrate basic gates and small period-finding concepts.
"""

from __future__ import annotations

import numpy as np

try:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    QISKIT_AVAILABLE = True
except ImportError:
    QISKIT_AVAILABLE = False


def hadamard_superposition(num_qubits: int = 3) -> QuantumCircuit | None:
    """
    Build a circuit that puts qubits in uniform superposition (|0...+0> + ... + |1...+1>).
    Foundation for quantum parallelism in Shor-style algorithms.
    """
    if not QISKIT_AVAILABLE:
        return None
    qc = QuantumCircuit(num_qubits)
    for i in range(num_qubits):
        qc.h(i)
    return qc


def get_statevector(circuit: QuantumCircuit) -> np.ndarray:
    """Return the state vector of the circuit (assuming it has no measurements)."""
    if not QISKIT_AVAILABLE:
        return np.array([])
    return np.array(Statevector(circuit).data)


def demo_superposition() -> str:
    """
    Text summary of what a small superposition looks like.
    """
    if not QISKIT_AVAILABLE:
        return "Qiskit not installed. pip install qiskit qiskit-aer"
    qc = hadamard_superposition(2)
    sv = get_statevector(qc)
    return (
        f"2-qubit Hadamard superposition:\n"
        f"State vector (approx): {np.round(sv, 4)}\n"
        f"All 4 basis states |00>,|01>,|10>,|11> have equal amplitude 1/2."
    )
