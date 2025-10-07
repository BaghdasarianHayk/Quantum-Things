"""
Metrics module for analyzing photonic experiments.

This module provides functions to compute various quantum and information-theoretic
metrics for photonic systems:
- Shannon entropy: Measure of output distribution spread
- Geometric phase: Topological phase accumulated in closed loops
- KL-divergence: Measure of noise sensitivity
- Fidelity: Quantum state similarity
"""

import numpy as np
from typing import List, Optional


def compute_shannon_entropy(probabilities: np.ndarray, base: float = 2.0) -> float:
    """
    Compute Shannon entropy of a probability distribution.
    
    Shannon entropy measures the uncertainty or "spread" of a probability distribution:
        H = -Σ p_i log_base(p_i)
    
    For a uniform distribution over N outcomes: H = log_base(N)
    For a deterministic distribution (one p_i = 1): H = 0
    
    Args:
        probabilities: Probability distribution (must sum to 1)
        base: Logarithm base (2 for bits, e for nats). Default is 2.
    
    Returns:
        Shannon entropy in units determined by base
    
    Raises:
        ValueError: If probabilities are invalid
    
    Examples:
        >>> # Uniform distribution over 4 outcomes
        >>> probs = np.array([0.25, 0.25, 0.25, 0.25])
        >>> entropy = compute_shannon_entropy(probs)
        >>> np.isclose(entropy, 2.0)  # log2(4) = 2 bits
        True
        
        >>> # Deterministic distribution
        >>> probs = np.array([1.0, 0.0, 0.0, 0.0])
        >>> entropy = compute_shannon_entropy(probs)
        >>> np.isclose(entropy, 0.0)
        True
    """
    # Validate probabilities
    if not np.isclose(np.sum(probabilities), 1.0, atol=1e-6):
        raise ValueError(
            f"Probabilities must sum to 1, got sum = {np.sum(probabilities)}"
        )
    
    if np.any(probabilities < 0):
        raise ValueError("Probabilities must be non-negative")
    
    # Filter out zero probabilities (0 * log(0) = 0 by convention)
    nonzero_probs = probabilities[probabilities > 0]
    
    # Compute entropy
    if base == 2.0:
        entropy = -np.sum(nonzero_probs * np.log2(nonzero_probs))
    elif base == np.e:
        entropy = -np.sum(nonzero_probs * np.log(nonzero_probs))
    else:
        entropy = -np.sum(nonzero_probs * np.log(nonzero_probs) / np.log(base))
    
    return float(entropy)


def compute_geometric_phase(unitaries: List[np.ndarray],
                           initial_state: np.ndarray,
                           return_total_phase: bool = False) -> float:
    """
    Compute geometric (Berry) phase for a closed loop of unitary operations.
    
    For a cyclic evolution through unitaries U₁, U₂, ..., Uₖ, the geometric phase is:
        φ_geom = arg(⟨ψ₀|Uₖ...U₂U₁|ψ₀⟩) - φ_dynamic
    
    For simplicity, we assume the dynamic phase is zero (symmetric evolution).
    Thus: φ_geom ≈ arg(⟨ψ₀|U_total|ψ₀⟩)
    
    Physical interpretation:
    - Geometric phase depends only on the path in parameter space, not the rate
    - It's a topological property of the evolution
    - Non-zero geometric phase indicates non-trivial topology
    
    Args:
        unitaries: List of unitary matrices forming a closed loop
        initial_state: Initial quantum state vector
        return_total_phase: If True, return total phase instead of just geometric
    
    Returns:
        Geometric phase in radians [-π, π]
    
    Examples:
        >>> # Simple example with identity (should give 0 phase)
        >>> U = np.eye(4, dtype=np.complex128)
        >>> psi = np.array([1, 0, 0, 0], dtype=np.complex128)
        >>> phase = compute_geometric_phase([U], psi)
        >>> np.isclose(phase, 0.0)
        True
    """
    # Validate initial state
    if not np.isclose(np.linalg.norm(initial_state), 1.0, atol=1e-6):
        raise ValueError("Initial state must be normalized")
    
    # Compose all unitaries: U_total = Uₖ @ ... @ U₂ @ U₁
    u_total = np.eye(len(initial_state), dtype=np.complex128)
    for unitary in unitaries:
        u_total = unitary @ u_total
    
    # Compute final state
    final_state = u_total @ initial_state
    
    # Compute overlap: ⟨ψ₀|ψ_final⟩
    overlap = np.vdot(initial_state, final_state)
    
    # Extract phase
    total_phase = np.angle(overlap)
    
    if return_total_phase:
        return float(total_phase)
    
    # For geometric phase, we assume dynamic phase = 0
    # In a more sophisticated treatment, we would compute:
    # φ_dynamic = ∫ ⟨ψ(t)|H|ψ(t)⟩ dt
    # Here we approximate φ_geom ≈ φ_total
    geometric_phase = total_phase
    
    return float(geometric_phase)


def compute_kl_divergence(p: np.ndarray, q: np.ndarray, epsilon: float = 1e-10) -> float:
    """
    Compute Kullback-Leibler divergence between two probability distributions.
    
    KL-divergence measures how one probability distribution differs from another:
        D_KL(P||Q) = Σ p_i log(p_i / q_i)
    
    Properties:
    - D_KL(P||Q) ≥ 0, with equality iff P = Q
    - Not symmetric: D_KL(P||Q) ≠ D_KL(Q||P) in general
    - Measures information lost when Q is used to approximate P
    
    Physical interpretation in our context:
    - P: Clean (noiseless) probability distribution
    - Q: Noisy probability distribution
    - D_KL(P||Q): Information loss due to noise
    
    Args:
        p: First probability distribution (reference)
        q: Second probability distribution (approximation)
        epsilon: Small value added to avoid log(0)
    
    Returns:
        KL-divergence in nats (natural logarithm)
    
    Raises:
        ValueError: If distributions are invalid
    
    Examples:
        >>> # Identical distributions
        >>> p = np.array([0.25, 0.25, 0.25, 0.25])
        >>> q = np.array([0.25, 0.25, 0.25, 0.25])
        >>> kl = compute_kl_divergence(p, q)
        >>> np.isclose(kl, 0.0, atol=1e-6)
        True
    """
    # Validate distributions
    if len(p) != len(q):
        raise ValueError(f"Distributions must have same length: {len(p)} vs {len(q)}")
    
    if not np.isclose(np.sum(p), 1.0, atol=1e-6):
        raise ValueError(f"p must sum to 1, got {np.sum(p)}")
    
    if not np.isclose(np.sum(q), 1.0, atol=1e-6):
        raise ValueError(f"q must sum to 1, got {np.sum(q)}")
    
    # Add epsilon to avoid log(0)
    p_safe = np.clip(p, epsilon, 1.0)
    q_safe = np.clip(q, epsilon, 1.0)
    
    # Compute KL divergence
    kl_div = np.sum(p_safe * np.log(p_safe / q_safe))
    
    return float(kl_div)


def compute_fidelity(state1: np.ndarray, state2: np.ndarray) -> float:
    """
    Compute fidelity between two quantum states.
    
    For pure states |ψ₁⟩ and |ψ₂⟩:
        F = |⟨ψ₁|ψ₂⟩|²
    
    Properties:
    - 0 ≤ F ≤ 1
    - F = 1 for identical states
    - F = 0 for orthogonal states
    - Symmetric: F(ψ₁, ψ₂) = F(ψ₂, ψ₁)
    
    Physical interpretation:
    - Measures "closeness" of quantum states
    - Related to distinguishability
    - F close to 1: states are nearly identical
    
    Args:
        state1: First quantum state vector (must be normalized)
        state2: Second quantum state vector (must be normalized)
    
    Returns:
        Fidelity in range [0, 1]
    
    Raises:
        ValueError: If states are not normalized or have different dimensions
    
    Examples:
        >>> # Identical states
        >>> psi1 = np.array([1, 0, 0, 0], dtype=np.complex128)
        >>> psi2 = np.array([1, 0, 0, 0], dtype=np.complex128)
        >>> fid = compute_fidelity(psi1, psi2)
        >>> np.isclose(fid, 1.0)
        True
        
        >>> # Orthogonal states
        >>> psi1 = np.array([1, 0, 0, 0], dtype=np.complex128)
        >>> psi2 = np.array([0, 1, 0, 0], dtype=np.complex128)
        >>> fid = compute_fidelity(psi1, psi2)
        >>> np.isclose(fid, 0.0)
        True
    """
    # Validate dimensions
    if len(state1) != len(state2):
        raise ValueError(
            f"States must have same dimension: {len(state1)} vs {len(state2)}"
        )
    
    # Validate normalization
    norm1 = np.linalg.norm(state1)
    norm2 = np.linalg.norm(state2)
    
    if not np.isclose(norm1, 1.0, atol=1e-6):
        raise ValueError(f"state1 must be normalized, got norm = {norm1}")
    
    if not np.isclose(norm2, 1.0, atol=1e-6):
        raise ValueError(f"state2 must be normalized, got norm = {norm2}")
    
    # Compute overlap
    overlap = np.vdot(state1, state2)
    
    # Compute fidelity
    fidelity = np.abs(overlap) ** 2
    
    return float(fidelity)


def compute_purity(probabilities: np.ndarray) -> float:
    """
    Compute purity of a probability distribution.
    
    Purity is defined as:
        P = Σ p_i²
    
    Properties:
    - 1/N ≤ P ≤ 1 for N outcomes
    - P = 1 for pure (deterministic) state
    - P = 1/N for maximally mixed (uniform) state
    
    Args:
        probabilities: Probability distribution
    
    Returns:
        Purity in range [1/N, 1]
    
    Examples:
        >>> # Pure state
        >>> probs = np.array([1.0, 0.0, 0.0, 0.0])
        >>> purity = compute_purity(probs)
        >>> np.isclose(purity, 1.0)
        True
        
        >>> # Maximally mixed state
        >>> probs = np.array([0.25, 0.25, 0.25, 0.25])
        >>> purity = compute_purity(probs)
        >>> np.isclose(purity, 0.25)
        True
    """
    if not np.isclose(np.sum(probabilities), 1.0, atol=1e-6):
        raise ValueError(f"Probabilities must sum to 1, got {np.sum(probabilities)}")
    
    purity = np.sum(probabilities ** 2)
    return float(purity)


def compute_participation_ratio(probabilities: np.ndarray) -> float:
    """
    Compute participation ratio (inverse purity).
    
    Participation ratio measures the effective number of participating states:
        PR = 1 / (Σ p_i²)
    
    Properties:
    - 1 ≤ PR ≤ N for N outcomes
    - PR = 1 for deterministic state
    - PR = N for uniform distribution
    
    Args:
        probabilities: Probability distribution
    
    Returns:
        Participation ratio
    
    Examples:
        >>> # Uniform distribution over 4 states
        >>> probs = np.array([0.25, 0.25, 0.25, 0.25])
        >>> pr = compute_participation_ratio(probs)
        >>> np.isclose(pr, 4.0)
        True
    """
    purity = compute_purity(probabilities)
    return float(1.0 / purity)


def compute_all_metrics(probabilities: np.ndarray,
                       amplitudes: Optional[np.ndarray] = None,
                       clean_probabilities: Optional[np.ndarray] = None) -> dict:
    """
    Compute all available metrics for an experiment.
    
    Args:
        probabilities: Output probability distribution
        amplitudes: Output amplitude vector (optional, for additional metrics)
        clean_probabilities: Clean (noiseless) probabilities for comparison (optional)
    
    Returns:
        Dictionary with all computed metrics
    
    Examples:
        >>> probs = np.array([0.4, 0.3, 0.2, 0.1])
        >>> metrics = compute_all_metrics(probs)
        >>> 'shannon_entropy' in metrics
        True
    """
    metrics = {}
    
    # Always compute these
    metrics['shannon_entropy'] = compute_shannon_entropy(probabilities)
    metrics['purity'] = compute_purity(probabilities)
    metrics['participation_ratio'] = compute_participation_ratio(probabilities)
    
    # Compute KL divergence if clean probabilities provided
    if clean_probabilities is not None:
        metrics['kl_divergence'] = compute_kl_divergence(clean_probabilities, probabilities)
    
    # Compute fidelity if amplitudes provided
    if amplitudes is not None and clean_probabilities is not None:
        # Reconstruct clean amplitudes (assuming real and positive for simplicity)
        clean_amplitudes = np.sqrt(clean_probabilities)
        metrics['fidelity'] = compute_fidelity(clean_amplitudes, amplitudes)
    
    return metrics
