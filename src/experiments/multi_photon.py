"""
Multi-photon experiments module.

Implements 2+ photon quantum interference, Hong-Ou-Mandel effect,
and Boson Sampling with permanent calculation.

Physical basis:
- Fock states: |n₁, n₂, ..., nₘ⟩ where nᵢ = number of photons in mode i
- Boson statistics: Indistinguishable photons bunch together
- Hong-Ou-Mandel: Two photons on BS → |2,0⟩ or |0,2⟩ (never |1,1⟩)
"""

import numpy as np
import math
from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass, field
from itertools import combinations_with_replacement, permutations
import datetime

from ..optics.topology_builder import TopologyBuilder
from ..optics.phases import create_noisy_unitary


@dataclass
class MultiPhotonResult:
    """
    Result of multi-photon experiment.
    
    Attributes:
        output_probabilities: Probability for each Fock state
        fock_basis: List of Fock states (basis)
        bunching_probability: Probability of photons bunching
        coincidence_probabilities: Dict of coincidence measurements
        entanglement_entropy: Entanglement measure
        visibility: Hong-Ou-Mandel visibility (for 2-photon)
        metadata: Experiment metadata
    """
    output_probabilities: np.ndarray
    fock_basis: List[Tuple[int, ...]]
    bunching_probability: float
    coincidence_probabilities: Dict[str, float]
    entanglement_entropy: float
    visibility: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


def generate_fock_basis(n_photons: int, n_modes: int) -> List[Tuple[int, ...]]:
    """
    Generate all Fock states with n_photons distributed over n_modes.
    
    Example: n_photons=2, n_modes=3
    → [(2,0,0), (1,1,0), (1,0,1), (0,2,0), (0,1,1), (0,0,2)]
    
    Args:
        n_photons: Total number of photons
        n_modes: Number of optical modes
    
    Returns:
        List of Fock states as tuples
    
    Examples:
        >>> generate_fock_basis(2, 3)
        [(2, 0, 0), (1, 1, 0), (1, 0, 1), (0, 2, 0), (0, 1, 1), (0, 0, 2)]
    """
    # Generate all ways to distribute n_photons into n_modes
    basis = []
    
    # Use stars and bars: choose n_photons positions from n_modes+n_photons-1
    for combo in combinations_with_replacement(range(n_modes), n_photons):
        state = [0] * n_modes
        for mode in combo:
            state[mode] += 1
        basis.append(tuple(state))
    
    # Remove duplicates and sort
    basis = sorted(list(set(basis)), reverse=True)
    
    return basis


def compute_permanent_ryser(matrix: np.ndarray) -> complex:
    """
    Compute permanent of matrix using Ryser's algorithm.
    
    Permanent is like determinant but with all positive signs:
    perm(A) = Σ_σ ∏ᵢ A[i, σ(i)]
    
    For Boson Sampling: P(output|input) = |perm(U_submatrix)|² / (n₁!n₂!...nₘ!)
    
    Args:
        matrix: Square complex matrix
    
    Returns:
        Permanent (complex number)
    
    Note:
        Complexity: O(2ⁿ n) - exponential but better than O(n!)
    """
    n = matrix.shape[0]
    
    # Gray code optimization for Ryser's formula
    # perm(A) = (-1)ⁿ Σ_S (-1)^|S| ∏ᵢ (Σⱼ∈S Aᵢⱼ)
    
    gray_code = [0] * (1 << n)
    sign = [1] * (1 << n)
    
    # Generate Gray code
    for i in range(1, 1 << n):
        k = (i ^ (i - 1)).bit_length() - 1
        gray_code[i] = gray_code[i - 1] ^ (1 << k)
        sign[i] = -sign[i - 1]
    
    # Compute row sums for each subset
    row_sums = np.zeros((1 << n, n), dtype=complex)
    row_sums[0] = np.sum(matrix, axis=1)
    
    for i in range(1, 1 << n):
        diff_bit = (gray_code[i] ^ gray_code[i - 1]).bit_length() - 1
        if gray_code[i] & (1 << diff_bit):
            # Add column
            row_sums[i] = row_sums[i - 1] + matrix[:, diff_bit]
        else:
            # Remove column
            row_sums[i] = row_sums[i - 1] - matrix[:, diff_bit]
    
    # Compute permanent
    permanent = 0
    for i in range(1 << n):
        permanent += sign[i] * np.prod(row_sums[i])
    
    permanent *= (-1) ** n
    
    return permanent


def fock_state_to_index(state: Tuple[int, ...], basis: List[Tuple[int, ...]]) -> int:
    """Convert Fock state to index in basis."""
    return basis.index(state)


def index_to_fock_state(index: int, basis: List[Tuple[int, ...]]) -> Tuple[int, ...]:
    """Convert index to Fock state."""
    return basis[index]


class MultiPhotonExperiment:
    """
    Multi-photon quantum interference experiment.
    
    Simulates n photons propagating through a photonic circuit.
    Uses permanent calculation for Boson statistics.
    """
    
    def __init__(self,
                 n_photons: int,
                 topology_builder: TopologyBuilder,
                 initial_state: Tuple[int, ...],
                 noise_params: Optional[Dict[str, Any]] = None,
                 rng: Optional[np.random.Generator] = None):
        """
        Initialize multi-photon experiment.
        
        Args:
            n_photons: Number of photons
            topology_builder: Builder for circuit topology
            initial_state: Initial Fock state, e.g., (1,1,0,0) for 2 photons
            noise_params: Noise parameters
            rng: Random number generator
        """
        self.n_photons = n_photons
        self.topology_builder = topology_builder
        self.initial_state = initial_state
        self.noise_params = noise_params or {}
        self.rng = rng or np.random.default_rng()
        
        # Validate initial state
        if sum(initial_state) != n_photons:
            raise ValueError(
                f"Initial state has {sum(initial_state)} photons, expected {n_photons}"
            )
        
        self.n_modes = len(initial_state)
        
        # Generate Fock basis
        self.fock_basis = generate_fock_basis(n_photons, self.n_modes)
        self.n_basis_states = len(self.fock_basis)
    
    def run(self) -> MultiPhotonResult:
        """
        Run multi-photon experiment.
        
        Returns:
            MultiPhotonResult with probabilities and metrics
        """
        # Build unitary matrix
        clean_unitary = self.topology_builder.build_unitary()
        
        # Apply noise
        noisy_unitary = self._apply_noise(clean_unitary)
        
        # Compute output probabilities
        output_probs = self._compute_output_probabilities(noisy_unitary)
        
        # Compute metrics
        bunching_prob = self._compute_bunching_probability(output_probs)
        coincidences = self._compute_coincidences(output_probs)
        entanglement = self._compute_entanglement_entropy(output_probs)
        
        # Compute visibility for 2-photon case
        visibility = None
        if self.n_photons == 2:
            visibility = self._compute_hom_visibility(output_probs)
        
        # Create metadata
        metadata = {
            'n_photons': self.n_photons,
            'n_modes': self.n_modes,
            'n_basis_states': self.n_basis_states,
            'initial_state': self.initial_state,
            'topology': self.topology_builder.topology_type,
            'timestamp': datetime.datetime.now().isoformat(),
        }
        
        return MultiPhotonResult(
            output_probabilities=output_probs,
            fock_basis=self.fock_basis,
            bunching_probability=bunching_prob,
            coincidence_probabilities=coincidences,
            entanglement_entropy=entanglement,
            visibility=visibility,
            metadata=metadata
        )
    
    def _apply_noise(self, clean_unitary: np.ndarray) -> np.ndarray:
        """Apply noise to unitary matrix."""
        phase_noise_std = self.noise_params.get('phase_noise_std', 0.0)
        pol_noise_std = self.noise_params.get('polarization_noise_std', 0.0)
        local_pert = self.noise_params.get('local_perturbations', {})
        
        if phase_noise_std == 0 and pol_noise_std == 0 and not local_pert:
            return clean_unitary
        
        return create_noisy_unitary(
            clean_unitary,
            phase_noise_std,
            pol_noise_std,
            self.rng,
            local_pert
        )
    
    def _compute_output_probabilities(self, unitary: np.ndarray) -> np.ndarray:
        """
        Compute output probabilities for all Fock states.
        
        For each output Fock state |out⟩:
        P(out|in) = |⟨out|U|in⟩|² = |perm(U_submatrix)|² / (n₁!n₂!...nₘ!)
        
        where U_submatrix is constructed from input/output occupation numbers.
        """
        probabilities = np.zeros(self.n_basis_states)
        
        input_idx = fock_state_to_index(self.initial_state, self.fock_basis)
        
        for output_idx, output_state in enumerate(self.fock_basis):
            # Construct submatrix for permanent calculation
            submatrix = self._construct_submatrix(
                unitary, self.initial_state, output_state
            )
            
            # Compute permanent
            perm = compute_permanent_ryser(submatrix)
            
            # Compute probability
            # P = |perm|² / (n₁! n₂! ... nₘ!)
            factorial_product = np.prod([math.factorial(n) for n in output_state])
            probabilities[output_idx] = np.abs(perm) ** 2 / factorial_product
        
        # Normalize (should already be normalized, but ensure numerical stability)
        probabilities /= np.sum(probabilities)
        
        return probabilities
    
    def _construct_submatrix(self,
                            unitary: np.ndarray,
                            input_state: Tuple[int, ...],
                            output_state: Tuple[int, ...]) -> np.ndarray:
        """
        Construct submatrix for permanent calculation.
        
        For input |n₁, n₂, ...⟩ and output |m₁, m₂, ...⟩:
        - Repeat row i of U exactly mᵢ times
        - Repeat column j of U exactly nⱼ times
        
        Result is n_photons × n_photons matrix.
        """
        # Create lists of row and column indices
        row_indices = []
        for mode, count in enumerate(output_state):
            row_indices.extend([mode] * count)
        
        col_indices = []
        for mode, count in enumerate(input_state):
            col_indices.extend([mode] * count)
        
        # Extract submatrix
        submatrix = unitary[np.ix_(row_indices, col_indices)]
        
        return submatrix
    
    def _compute_bunching_probability(self, probabilities: np.ndarray) -> float:
        """
        Compute probability of photon bunching.
        
        Bunching: Multiple photons in same mode (e.g., |2,0⟩, |3,0⟩, etc.)
        """
        bunching_prob = 0.0
        
        for idx, state in enumerate(self.fock_basis):
            # Check if any mode has more than 1 photon
            if any(n > 1 for n in state):
                bunching_prob += probabilities[idx]
        
        return float(bunching_prob)
    
    def _compute_coincidences(self, probabilities: np.ndarray) -> Dict[str, float]:
        """
        Compute coincidence probabilities.
        
        Coincidence: Detecting photons in specific modes simultaneously.
        """
        coincidences = {}
        
        # Two-fold coincidences (for 2+ photons)
        if self.n_photons >= 2:
            for i in range(self.n_modes):
                for j in range(i + 1, self.n_modes):
                    prob = 0.0
                    for idx, state in enumerate(self.fock_basis):
                        if state[i] >= 1 and state[j] >= 1:
                            prob += probabilities[idx]
                    coincidences[f'C({i},{j})'] = float(prob)
        
        return coincidences
    
    def _compute_entanglement_entropy(self, probabilities: np.ndarray) -> float:
        """
        Compute entanglement entropy (simplified measure).
        
        For multi-photon states, use Shannon entropy as proxy:
        S = -Σ pᵢ log(pᵢ)
        """
        # Filter out zero probabilities
        nonzero_probs = probabilities[probabilities > 1e-15]
        
        if len(nonzero_probs) == 0:
            return 0.0
        
        entropy = -np.sum(nonzero_probs * np.log2(nonzero_probs))
        return float(entropy)
    
    def _compute_hom_visibility(self, probabilities: np.ndarray) -> float:
        """
        Compute Hong-Ou-Mandel visibility (for 2-photon case).
        
        Visibility V = (P_max - P_min) / (P_max + P_min)
        
        For perfect HOM: V = 1 (complete destructive interference in |1,1⟩)
        For distinguishable: V = 0
        """
        if self.n_photons != 2:
            return 0.0
        
        # Find probability of |1,1,0,0,...⟩ states (no bunching)
        no_bunching_prob = 0.0
        for idx, state in enumerate(self.fock_basis):
            if all(n <= 1 for n in state):
                no_bunching_prob += probabilities[idx]
        
        # Bunching probability
        bunching_prob = 1.0 - no_bunching_prob
        
        # Visibility
        if bunching_prob + no_bunching_prob == 0:
            return 0.0
        
        visibility = abs(bunching_prob - no_bunching_prob) / (bunching_prob + no_bunching_prob)
        
        return float(visibility)


def run_hong_ou_mandel_experiment(n_modes: int,
                                  topology_type: str = 'linear',
                                  topology_params: Optional[Dict] = None,
                                  noise_params: Optional[Dict] = None,
                                  seed: Optional[int] = None) -> MultiPhotonResult:
    """
    Convenience function for Hong-Ou-Mandel experiment.
    
    Two photons enter adjacent modes of a beam splitter.
    Measures bunching probability and visibility.
    
    Args:
        n_modes: Number of modes
        topology_type: Topology type
        topology_params: Topology parameters
        noise_params: Noise parameters
        seed: Random seed
    
    Returns:
        MultiPhotonResult
    
    Examples:
        >>> # Classic HOM experiment
        >>> result = run_hong_ou_mandel_experiment(
        ...     n_modes=4,
        ...     topology_type='linear',
        ...     seed=42
        ... )
        >>> print(f"Visibility: {result.visibility:.3f}")
        >>> print(f"Bunching: {result.bunching_probability:.3f}")
    """
    # Initial state: 2 photons in first two modes
    initial_state = tuple([1, 1] + [0] * (n_modes - 2))
    
    # Create RNG
    rng = np.random.default_rng(seed)
    
    # Create topology builder
    topology_builder = TopologyBuilder(
        n_modes=n_modes,
        topology_type=topology_type,
        topology_params=topology_params or {},
        rng=rng
    )
    
    # Create experiment
    experiment = MultiPhotonExperiment(
        n_photons=2,
        topology_builder=topology_builder,
        initial_state=initial_state,
        noise_params=noise_params,
        rng=rng
    )
    
    # Run
    return experiment.run()


def run_boson_sampling_experiment(n_photons: int,
                                  n_modes: int,
                                  initial_state: Optional[Tuple[int, ...]] = None,
                                  topology_type: str = 'random',
                                  topology_params: Optional[Dict] = None,
                                  noise_params: Optional[Dict] = None,
                                  seed: Optional[int] = None) -> MultiPhotonResult:
    """
    Run Boson Sampling experiment.
    
    Boson Sampling is a quantum computational task that is believed to be
    hard for classical computers but easy for quantum computers.
    
    Args:
        n_photons: Number of photons
        n_modes: Number of modes (should be >> n_photons)
        initial_state: Initial Fock state (default: all photons in first modes)
        topology_type: Topology type (random recommended)
        topology_params: Topology parameters
        noise_params: Noise parameters
        seed: Random seed
    
    Returns:
        MultiPhotonResult
    
    Examples:
        >>> # 3 photons, 6 modes
        >>> result = run_boson_sampling_experiment(
        ...     n_photons=3,
        ...     n_modes=6,
        ...     topology_type='random',
        ...     seed=42
        ... )
        >>> print(f"Output entropy: {result.entanglement_entropy:.3f}")
    """
    # Default initial state: all photons in first modes
    if initial_state is None:
        initial_state = tuple([1] * n_photons + [0] * (n_modes - n_photons))
    
    # Create RNG
    rng = np.random.default_rng(seed)
    
    # Create topology builder
    topology_builder = TopologyBuilder(
        n_modes=n_modes,
        topology_type=topology_type,
        topology_params=topology_params or {},
        rng=rng
    )
    
    # Create experiment
    experiment = MultiPhotonExperiment(
        n_photons=n_photons,
        topology_builder=topology_builder,
        initial_state=initial_state,
        noise_params=noise_params,
        rng=rng
    )
    
    # Run
    return experiment.run()
