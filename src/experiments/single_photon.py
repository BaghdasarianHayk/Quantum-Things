"""
Single photon experiment module.

This module implements single-photon path-encoded experiments in photonic circuits.
A single photon propagates through a network of beam splitters and phase shifters,
and we analyze the output probability distribution.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import Dict, Any, Optional
import datetime

from ..optics.topology_builder import TopologyBuilder
from ..optics.phases import create_noisy_unitary
from .metrics import compute_all_metrics


@dataclass
class ExperimentResult:
    """
    Result of a single photon experiment.
    
    Attributes:
        amplitudes: Complex amplitudes at output modes
        probabilities: Probability distribution at output modes
        metrics: Dictionary of computed metrics
        metadata: Experiment metadata (seed, timestamp, parameters, etc.)
    """
    amplitudes: np.ndarray
    probabilities: np.ndarray
    metrics: Dict[str, float]
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate result data."""
        if len(self.amplitudes) != len(self.probabilities):
            raise ValueError(
                f"Amplitudes and probabilities must have same length: "
                f"{len(self.amplitudes)} vs {len(self.probabilities)}"
            )
        
        # Verify probability normalization
        prob_sum = np.sum(self.probabilities)
        if not np.isclose(prob_sum, 1.0, atol=1e-6):
            raise ValueError(
                f"Probabilities must sum to 1, got {prob_sum}"
            )


class SinglePhotonExperiment:
    """
    Single photon path-encoded experiment.
    
    Simulates the propagation of a single photon through a photonic circuit
    with specified topology and noise characteristics.
    """
    
    def __init__(self,
                 topology_builder: TopologyBuilder,
                 noise_params: Optional[Dict[str, Any]] = None,
                 rng: Optional[np.random.Generator] = None):
        """
        Initialize single photon experiment.
        
        Args:
            topology_builder: Builder for circuit topology
            noise_params: Noise parameters dict with keys:
                - 'phase_noise_std': Phase noise standard deviation
                - 'polarization_noise_std': Polarization noise std
                - 'local_perturbations': Dict of local perturbations
            rng: Random number generator for reproducibility
        """
        self.topology_builder = topology_builder
        self.noise_params = noise_params or {}
        self.rng = rng or np.random.default_rng()
        
        # Extract noise parameters
        self.phase_noise_std = self.noise_params.get('phase_noise_std', 0.0)
        self.polarization_noise_std = self.noise_params.get('polarization_noise_std', 0.0)
        self.local_perturbations = self.noise_params.get('local_perturbations', {})
    
    def run(self, 
            initial_mode: int = 0,
            compute_clean: bool = True) -> ExperimentResult:
        """
        Run the single photon experiment.
        
        Args:
            initial_mode: Input mode for the single photon (default: 0)
            compute_clean: If True, also compute clean (noiseless) result for comparison
        
        Returns:
            ExperimentResult with amplitudes, probabilities, and metrics
        """
        # Build clean topology unitary
        clean_unitary = self.topology_builder.build_unitary()
        n_modes = clean_unitary.shape[0]
        
        # Validate initial mode
        if initial_mode < 0 or initial_mode >= n_modes:
            raise ValueError(
                f"initial_mode must be in [0, {n_modes-1}], got {initial_mode}"
            )
        
        # Create initial state: single photon in specified mode
        initial_state = self._create_initial_state(n_modes, initial_mode)
        
        # Apply noise to unitary
        noisy_unitary = self._apply_noise(clean_unitary)
        
        # Compute output state
        output_state = self._compute_output_state(noisy_unitary, initial_state)
        
        # Compute probabilities
        probabilities = self._compute_probabilities(output_state)
        
        # Compute clean result if requested
        clean_probabilities = None
        if compute_clean and (self.phase_noise_std > 0 or self.polarization_noise_std > 0):
            clean_output = self._compute_output_state(clean_unitary, initial_state)
            clean_probabilities = self._compute_probabilities(clean_output)
        
        # Compute metrics
        metrics = compute_all_metrics(
            probabilities,
            amplitudes=output_state,
            clean_probabilities=clean_probabilities
        )
        
        # Create metadata
        metadata = self._create_metadata(
            n_modes=n_modes,
            initial_mode=initial_mode,
            topology_type=self.topology_builder.topology_type
        )
        
        # Create result
        result = ExperimentResult(
            amplitudes=output_state,
            probabilities=probabilities,
            metrics=metrics,
            metadata=metadata
        )
        
        return result
    
    def _create_initial_state(self, n_modes: int, initial_mode: int = 0) -> np.ndarray:
        """
        Create initial state with single photon in specified mode.
        
        Initial state: |ψ₀⟩ = |initial_mode⟩
        Represented as: [0, 0, ..., 1, ..., 0] with 1 at position initial_mode
        
        Args:
            n_modes: Total number of modes
            initial_mode: Mode containing the photon
        
        Returns:
            Normalized state vector
        """
        initial_state = np.zeros(n_modes, dtype=np.complex128)
        initial_state[initial_mode] = 1.0
        return initial_state
    
    def _apply_noise(self, clean_unitary: np.ndarray) -> np.ndarray:
        """
        Apply noise to the unitary matrix.
        
        Applies phase noise, polarization noise, and local perturbations
        according to the noise parameters.
        
        Args:
            clean_unitary: Clean (noiseless) unitary matrix
        
        Returns:
            Noisy unitary matrix
        """
        if (self.phase_noise_std == 0 and 
            self.polarization_noise_std == 0 and 
            not self.local_perturbations):
            # No noise, return clean unitary
            return clean_unitary
        
        # Apply comprehensive noise model
        noisy_unitary = create_noisy_unitary(
            clean_unitary,
            self.phase_noise_std,
            self.polarization_noise_std,
            self.rng,
            self.local_perturbations
        )
        
        return noisy_unitary
    
    def _compute_output_state(self, 
                             unitary: np.ndarray,
                             initial_state: np.ndarray) -> np.ndarray:
        """
        Compute output state after unitary evolution.
        
        Evolution: |ψ_out⟩ = U|ψ_in⟩
        
        Args:
            unitary: Unitary evolution matrix
            initial_state: Initial state vector
        
        Returns:
            Output state vector (normalized)
        """
        output_state = unitary @ initial_state
        
        # Verify normalization (should be preserved by unitary)
        norm = np.linalg.norm(output_state)
        if not np.isclose(norm, 1.0, atol=1e-6):
            # Renormalize if needed (shouldn't happen for true unitary)
            output_state = output_state / norm
        
        return output_state
    
    def _compute_probabilities(self, amplitudes: np.ndarray) -> np.ndarray:
        """
        Compute probabilities from amplitudes.
        
        Probability: P_i = |amplitude_i|²
        
        Args:
            amplitudes: Complex amplitude vector
        
        Returns:
            Probability distribution (real, non-negative, sums to 1)
        """
        probabilities = np.abs(amplitudes) ** 2
        
        # Ensure exact normalization
        probabilities = probabilities / np.sum(probabilities)
        
        return probabilities
    
    def _create_metadata(self, **kwargs) -> Dict[str, Any]:
        """
        Create metadata dictionary for the experiment.
        
        Args:
            **kwargs: Additional metadata fields
        
        Returns:
            Metadata dictionary
        """
        metadata = {
            'timestamp': datetime.datetime.now().isoformat(),
            'phase_noise_std': self.phase_noise_std,
            'polarization_noise_std': self.polarization_noise_std,
            'has_local_perturbations': bool(self.local_perturbations),
        }
        
        # Add any additional metadata
        metadata.update(kwargs)
        
        return metadata


def run_single_photon_experiment(n_modes: int,
                                 topology_type: str,
                                 topology_params: Optional[Dict[str, Any]] = None,
                                 noise_params: Optional[Dict[str, Any]] = None,
                                 initial_mode: int = 0,
                                 seed: Optional[int] = None) -> ExperimentResult:
    """
    Convenience function to run a single photon experiment.
    
    Args:
        n_modes: Number of optical modes
        topology_type: Type of topology ('linear', 'loop', 'cross', 'random', 'custom')
        topology_params: Parameters for topology construction
        noise_params: Noise parameters
        initial_mode: Initial mode for photon
        seed: Random seed
    
    Returns:
        ExperimentResult
    
    Examples:
        >>> # Run experiment with linear topology
        >>> result = run_single_photon_experiment(
        ...     n_modes=8,
        ...     topology_type='linear',
        ...     seed=42
        ... )
        >>> result.probabilities.shape
        (8,)
        >>> np.isclose(np.sum(result.probabilities), 1.0)
        True
    """
    # Create RNG
    rng = np.random.default_rng(seed)
    
    # Create topology builder
    topology_builder = TopologyBuilder(
        n_modes=n_modes,
        topology_type=topology_type,
        topology_params=topology_params,
        rng=rng
    )
    
    # Create experiment
    experiment = SinglePhotonExperiment(
        topology_builder=topology_builder,
        noise_params=noise_params,
        rng=rng
    )
    
    # Run experiment
    result = experiment.run(initial_mode=initial_mode)
    
    return result
