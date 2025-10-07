"""
Beam splitter module for photonic circuits.

This module implements beam splitter unitary matrices and verification functions.
The standard 50/50 beam splitter is implemented using the convention:

    BS = (1/√2) * [[1,  i],
                   [i,  1]]

This convention ensures:
- Unitarity: BS† BS = I
- 50/50 splitting: Equal probability for transmission and reflection
- Proper phase relationships for quantum interference
"""

import numpy as np
from typing import Optional


class UnitarityError(Exception):
    """Exception raised when unitarity check fails."""
    pass


def create_beam_splitter(reflectivity: float = 0.5) -> np.ndarray:
    """
    Create a unitary matrix for a beam splitter.
    
    For a 50/50 beam splitter (reflectivity = 0.5), the matrix is:
        BS = (1/√2) * [[1,  i],
                       [i,  1]]
    
    For arbitrary reflectivity R, the matrix is:
        BS = [[√(1-R),    i√R  ],
              [i√R,       √(1-R)]]
    
    Physical interpretation:
    - Element (0,0): Transmission amplitude for input port 0
    - Element (0,1): Reflection amplitude from input port 1 to output port 0
    - Element (1,0): Reflection amplitude from input port 0 to output port 1
    - Element (1,1): Transmission amplitude for input port 1
    
    Args:
        reflectivity: Reflection coefficient (0 to 1). Default is 0.5 for 50/50 BS.
    
    Returns:
        2x2 complex unitary matrix representing the beam splitter
    
    Raises:
        ValueError: If reflectivity is not in [0, 1]
    
    Examples:
        >>> bs = create_beam_splitter()  # 50/50 beam splitter
        >>> bs.shape
        (2, 2)
        >>> verify_unitarity(bs)
        True
    """
    if not 0 <= reflectivity <= 1:
        raise ValueError(f"Reflectivity must be in [0, 1], got {reflectivity}")
    
    # Calculate transmission and reflection amplitudes
    t = np.sqrt(1 - reflectivity)  # Transmission amplitude
    r = np.sqrt(reflectivity)       # Reflection amplitude
    
    # Construct beam splitter matrix with proper phase convention
    # Using i (imaginary unit) for reflection to ensure unitarity
    bs_matrix = np.array([
        [t,      1j * r],
        [1j * r, t     ]
    ], dtype=np.complex128)
    
    return bs_matrix


def verify_unitarity(matrix: np.ndarray, tol: float = 1e-10) -> bool:
    """
    Verify that a matrix is unitary: U† U = I.
    
    A matrix U is unitary if its conjugate transpose U† (Hermitian adjoint)
    times itself equals the identity matrix.
    
    Args:
        matrix: Complex matrix to check
        tol: Tolerance for numerical errors (default: 1e-10)
    
    Returns:
        True if matrix is unitary within tolerance, False otherwise
    
    Examples:
        >>> bs = create_beam_splitter()
        >>> verify_unitarity(bs)
        True
        >>> non_unitary = np.array([[1, 0], [0, 2]])
        >>> verify_unitarity(non_unitary)
        False
    """
    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1]:
        return False
    
    n = matrix.shape[0]
    identity = np.eye(n, dtype=matrix.dtype)
    
    # Compute U† U
    product = np.conj(matrix.T) @ matrix
    
    # Check if product is close to identity
    return np.allclose(product, identity, atol=tol, rtol=tol)


def check_unitarity(matrix: np.ndarray, tol: float = 1e-10) -> None:
    """
    Check unitarity and raise exception if not unitary.
    
    Args:
        matrix: Complex matrix to check
        tol: Tolerance for numerical errors
    
    Raises:
        UnitarityError: If matrix is not unitary
    """
    if not verify_unitarity(matrix, tol):
        # Calculate deviation from unitarity
        n = matrix.shape[0]
        identity = np.eye(n, dtype=matrix.dtype)
        product = np.conj(matrix.T) @ matrix
        deviation = np.max(np.abs(product - identity))
        
        raise UnitarityError(
            f"Matrix is not unitary. Maximum deviation from identity: {deviation:.2e}"
        )


def create_extended_beam_splitter(n_modes: int, 
                                  port1: int, 
                                  port2: int,
                                  reflectivity: float = 0.5) -> np.ndarray:
    """
    Create a beam splitter acting on specific ports in a larger Hilbert space.
    
    This function embeds a 2x2 beam splitter into an n_modes × n_modes identity matrix,
    acting only on the specified ports.
    
    Args:
        n_modes: Total number of optical modes
        port1: First port index (0-based)
        port2: Second port index (0-based)
        reflectivity: Reflection coefficient
    
    Returns:
        n_modes × n_modes unitary matrix with BS acting on specified ports
    
    Raises:
        ValueError: If port indices are invalid
    
    Examples:
        >>> # Create BS acting on ports 0 and 1 in a 4-mode system
        >>> bs_extended = create_extended_beam_splitter(4, 0, 1)
        >>> bs_extended.shape
        (4, 4)
    """
    if port1 < 0 or port1 >= n_modes:
        raise ValueError(f"port1 must be in [0, {n_modes-1}], got {port1}")
    if port2 < 0 or port2 >= n_modes:
        raise ValueError(f"port2 must be in [0, {n_modes-1}], got {port2}")
    if port1 == port2:
        raise ValueError("port1 and port2 must be different")
    
    # Ensure port1 < port2 for consistency
    if port1 > port2:
        port1, port2 = port2, port1
    
    # Start with identity matrix
    extended_bs = np.eye(n_modes, dtype=np.complex128)
    
    # Get 2x2 beam splitter
    bs = create_beam_splitter(reflectivity)
    
    # Insert beam splitter elements at appropriate positions
    extended_bs[port1, port1] = bs[0, 0]
    extended_bs[port1, port2] = bs[0, 1]
    extended_bs[port2, port1] = bs[1, 0]
    extended_bs[port2, port2] = bs[1, 1]
    
    return extended_bs
