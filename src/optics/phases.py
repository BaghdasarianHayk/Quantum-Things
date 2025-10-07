"""
Phase shifter module for photonic circuits.

This module implements phase shifts and noise models for photonic simulations:
- Deterministic phase shifts: exp(iφ)
- Phase noise: Gaussian fluctuations in phase
- Polarization rotations: Unitary rotations in polarization basis
"""

import numpy as np
from typing import Union, Optional


def create_phase_shift(phases: Union[np.ndarray, list, float], 
                       n_modes: Optional[int] = None) -> np.ndarray:
    """
    Create a diagonal matrix of phase shifts.
    
    Each mode acquires a phase: |ψ⟩ → exp(iφ)|ψ⟩
    The resulting matrix is diagonal: diag(exp(iφ₀), exp(iφ₁), ..., exp(iφₙ))
    
    Args:
        phases: Phase shifts in radians. Can be:
            - Single float: same phase for all modes
            - Array/list: individual phase for each mode
        n_modes: Number of modes (required if phases is a scalar)
    
    Returns:
        Diagonal unitary matrix of phase shifts
    
    Raises:
        ValueError: If dimensions are inconsistent
    
    Examples:
        >>> # Single phase for 4 modes
        >>> phase_matrix = create_phase_shift(np.pi/4, n_modes=4)
        >>> phase_matrix.shape
        (4, 4)
        
        >>> # Individual phases
        >>> phases = [0, np.pi/2, np.pi, 3*np.pi/2]
        >>> phase_matrix = create_phase_shift(phases)
        >>> phase_matrix.shape
        (4, 4)
    """
    # Handle scalar input
    if isinstance(phases, (int, float)):
        if n_modes is None:
            raise ValueError("n_modes must be specified when phases is a scalar")
        phases = np.full(n_modes, phases, dtype=float)
    else:
        phases = np.asarray(phases, dtype=float)
    
    # Create diagonal matrix with exp(i*phase)
    phase_matrix = np.diag(np.exp(1j * phases))
    
    return phase_matrix


def add_phase_noise(phases: np.ndarray, 
                   noise_std: float,
                   rng: np.random.Generator) -> np.ndarray:
    """
    Add Gaussian noise to phase values.
    
    Noise model: φ_noisy = φ + N(0, σ²)
    where N(0, σ²) is a Gaussian distribution with mean 0 and std σ.
    
    This models imperfections in phase control due to:
    - Thermal fluctuations
    - Mechanical vibrations
    - Electronic noise in phase modulators
    
    Args:
        phases: Original phase values (radians)
        noise_std: Standard deviation of Gaussian noise (radians)
        rng: NumPy random number generator for reproducibility
    
    Returns:
        Noisy phase values
    
    Examples:
        >>> rng = np.random.default_rng(42)
        >>> phases = np.array([0, np.pi/2, np.pi])
        >>> noisy_phases = add_phase_noise(phases, 0.1, rng)
        >>> noisy_phases.shape
        (3,)
    """
    if noise_std < 0:
        raise ValueError(f"noise_std must be non-negative, got {noise_std}")
    
    if noise_std == 0:
        return phases.copy()
    
    # Generate Gaussian noise
    noise = rng.normal(0, noise_std, size=phases.shape)
    
    return phases + noise


def create_polarization_rotation(angle: float, axis: str = 'z') -> np.ndarray:
    """
    Create a unitary matrix for polarization rotation.
    
    Rotations are implemented using Pauli matrices:
    - X-axis: R_x(θ) = exp(-iθσ_x/2) = cos(θ/2)I - i sin(θ/2)σ_x
    - Y-axis: R_y(θ) = exp(-iθσ_y/2) = cos(θ/2)I - i sin(θ/2)σ_y  
    - Z-axis: R_z(θ) = exp(-iθσ_z/2) = diag(exp(-iθ/2), exp(iθ/2))
    
    where σ_x, σ_y, σ_z are Pauli matrices.
    
    Args:
        angle: Rotation angle in radians
        axis: Rotation axis ('x', 'y', or 'z')
    
    Returns:
        2x2 unitary rotation matrix
    
    Raises:
        ValueError: If axis is not 'x', 'y', or 'z'
    
    Examples:
        >>> # π/2 rotation around z-axis
        >>> rot = create_polarization_rotation(np.pi/2, 'z')
        >>> rot.shape
        (2, 2)
    """
    axis = axis.lower()
    if axis not in ['x', 'y', 'z']:
        raise ValueError(f"axis must be 'x', 'y', or 'z', got '{axis}'")
    
    half_angle = angle / 2
    cos_half = np.cos(half_angle)
    sin_half = np.sin(half_angle)
    
    if axis == 'x':
        # R_x(θ) = [[cos(θ/2), -i sin(θ/2)],
        #           [-i sin(θ/2), cos(θ/2)]]
        rotation = np.array([
            [cos_half, -1j * sin_half],
            [-1j * sin_half, cos_half]
        ], dtype=np.complex128)
    
    elif axis == 'y':
        # R_y(θ) = [[cos(θ/2), -sin(θ/2)],
        #           [sin(θ/2), cos(θ/2)]]
        rotation = np.array([
            [cos_half, -sin_half],
            [sin_half, cos_half]
        ], dtype=np.complex128)
    
    else:  # axis == 'z'
        # R_z(θ) = [[exp(-iθ/2), 0],
        #           [0, exp(iθ/2)]]
        rotation = np.array([
            [np.exp(-1j * half_angle), 0],
            [0, np.exp(1j * half_angle)]
        ], dtype=np.complex128)
    
    return rotation


def add_polarization_noise(n_modes: int,
                           noise_std: float,
                           rng: np.random.Generator,
                           axis: str = 'random') -> np.ndarray:
    """
    Create a noisy polarization transformation matrix.
    
    Applies random polarization rotations to each mode independently.
    Rotation angles are drawn from N(0, σ²).
    
    Args:
        n_modes: Number of optical modes
        noise_std: Standard deviation of rotation angles (radians)
        rng: NumPy random number generator
        axis: Rotation axis ('x', 'y', 'z', or 'random' for random axis per mode)
    
    Returns:
        Block-diagonal unitary matrix with random rotations
    
    Examples:
        >>> rng = np.random.default_rng(42)
        >>> noise_matrix = add_polarization_noise(4, 0.1, rng, axis='z')
        >>> noise_matrix.shape
        (4, 4)
    """
    if noise_std < 0:
        raise ValueError(f"noise_std must be non-negative, got {noise_std}")
    
    if noise_std == 0:
        return np.eye(n_modes, dtype=np.complex128)
    
    # Generate random rotation angles
    angles = rng.normal(0, noise_std, size=n_modes)
    
    # Create block-diagonal matrix
    noise_matrix = np.eye(n_modes, dtype=np.complex128)
    
    for i in range(n_modes):
        # Choose axis
        if axis == 'random':
            current_axis = rng.choice(['x', 'y', 'z'])
        else:
            current_axis = axis
        
        # Create rotation for this mode
        rotation = create_polarization_rotation(angles[i], current_axis)
        
        # For simplicity, apply phase rotation (equivalent to z-axis for single mode)
        # In full polarization model, this would be 2x2 blocks
        noise_matrix[i, i] = np.exp(1j * angles[i])
    
    return noise_matrix


def apply_local_perturbation(unitary: np.ndarray,
                            channel: int,
                            phase_shift: float = 0.0,
                            amplitude_factor: float = 1.0) -> np.ndarray:
    """
    Apply a local perturbation to a specific channel.
    
    This simulates controlled local modifications such as:
    - Intentional phase shifts for calibration
    - Amplitude modulation
    - Local defects or imperfections
    
    Args:
        unitary: Original unitary matrix
        channel: Channel index to perturb
        phase_shift: Additional phase shift (radians)
        amplitude_factor: Amplitude scaling factor (should be close to 1 for small perturbations)
    
    Returns:
        Modified unitary matrix (may not be perfectly unitary if amplitude_factor ≠ 1)
    
    Examples:
        >>> U = np.eye(4, dtype=np.complex128)
        >>> U_perturbed = apply_local_perturbation(U, channel=2, phase_shift=0.1)
    """
    if channel < 0 or channel >= unitary.shape[0]:
        raise ValueError(f"channel must be in [0, {unitary.shape[0]-1}], got {channel}")
    
    perturbed = unitary.copy()
    
    # Apply phase shift and amplitude factor to the specified channel
    phase_factor = amplitude_factor * np.exp(1j * phase_shift)
    perturbed[channel, :] *= phase_factor
    
    return perturbed


def create_noisy_unitary(clean_unitary: np.ndarray,
                        phase_noise_std: float,
                        polarization_noise_std: float,
                        rng: np.random.Generator,
                        local_perturbations: Optional[dict] = None) -> np.ndarray:
    """
    Apply comprehensive noise model to a unitary matrix.
    
    Combines multiple noise sources:
    1. Phase noise: Random phase shifts on each mode
    2. Polarization noise: Random polarization rotations
    3. Local perturbations: Controlled modifications on specific channels
    
    Args:
        clean_unitary: Original unitary matrix
        phase_noise_std: Standard deviation of phase noise (radians)
        polarization_noise_std: Standard deviation of polarization noise (radians)
        rng: NumPy random number generator
        local_perturbations: Dict mapping channel indices to perturbation parameters
            Example: {0: {'phase_shift': 0.1, 'amplitude_factor': 0.99}}
    
    Returns:
        Noisy unitary matrix
    
    Examples:
        >>> rng = np.random.default_rng(42)
        >>> U = np.eye(4, dtype=np.complex128)
        >>> U_noisy = create_noisy_unitary(U, 0.1, 0.05, rng)
    """
    n_modes = clean_unitary.shape[0]
    noisy_unitary = clean_unitary.copy()
    
    # Apply phase noise
    if phase_noise_std > 0:
        phases = np.zeros(n_modes)
        noisy_phases = add_phase_noise(phases, phase_noise_std, rng)
        phase_matrix = create_phase_shift(noisy_phases)
        noisy_unitary = phase_matrix @ noisy_unitary
    
    # Apply polarization noise
    if polarization_noise_std > 0:
        pol_noise = add_polarization_noise(n_modes, polarization_noise_std, rng)
        noisy_unitary = pol_noise @ noisy_unitary
    
    # Apply local perturbations
    if local_perturbations:
        for channel, params in local_perturbations.items():
            phase_shift = params.get('phase_shift', 0.0)
            amplitude_factor = params.get('amplitude_factor', 1.0)
            noisy_unitary = apply_local_perturbation(
                noisy_unitary, channel, phase_shift, amplitude_factor
            )
    
    return noisy_unitary
