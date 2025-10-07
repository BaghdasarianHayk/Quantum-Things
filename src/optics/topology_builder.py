"""
Topology builder module for photonic circuits.

This module constructs unitary matrices for various photonic circuit topologies:
- Linear: Sequential chain of beam splitters
- Loop: Cyclic topology with feedback
- Cross: Cross-connections between channels
- Random: Random connections (reproducible with seed)
- Custom: User-defined adjacency matrix
"""

import numpy as np
from typing import Optional, Dict, Any, List
from dataclasses import dataclass

from .bs import create_beam_splitter, create_extended_beam_splitter, verify_unitarity


class TopologyError(Exception):
    """Exception raised for invalid topology specifications."""
    pass


@dataclass
class TopologySpec:
    """
    Specification for a photonic circuit topology.
    
    Attributes:
        topology_type: Type of topology ('linear', 'loop', 'cross', 'random', 'custom')
        n_beam_splitters: Number of beam splitters
        adjacency_matrix: Custom adjacency matrix (for 'custom' topology)
        params: Additional topology-specific parameters
    """
    topology_type: str
    n_beam_splitters: int
    adjacency_matrix: Optional[np.ndarray] = None
    params: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.params is None:
            self.params = {}


class TopologyBuilder:
    """
    Builder for photonic circuit topologies.
    
    Constructs unitary matrices representing the evolution of quantum states
    through various photonic circuit configurations.
    """
    
    def __init__(self, 
                 n_modes: int,
                 topology_type: str,
                 topology_params: Optional[Dict[str, Any]] = None,
                 rng: Optional[np.random.Generator] = None):
        """
        Initialize topology builder.
        
        Args:
            n_modes: Number of optical modes (typically 2^n_bs for n_bs beam splitters)
            topology_type: Type of topology ('linear', 'loop', 'cross', 'random', 'custom')
            topology_params: Additional parameters for topology construction
            rng: Random number generator for reproducibility
        
        Raises:
            TopologyError: If parameters are invalid
        """
        self.n_modes = n_modes
        self.topology_type = topology_type.lower()
        self.topology_params = topology_params or {}
        self.rng = rng or np.random.default_rng()
        
        # Validate topology type
        valid_types = ['linear', 'loop', 'cross', 'random', 'custom']
        if self.topology_type not in valid_types:
            raise TopologyError(
                f"topology_type must be one of {valid_types}, got '{self.topology_type}'"
            )
        
        # Validate custom topology
        if self.topology_type == 'custom':
            if 'adjacency_matrix' not in self.topology_params:
                raise TopologyError(
                    "adjacency_matrix must be provided for 'custom' topology"
                )
    
    def build_unitary(self) -> np.ndarray:
        """
        Build the complete unitary matrix for the topology.
        
        Returns:
            Unitary matrix of shape (n_modes, n_modes)
        
        Raises:
            TopologyError: If topology construction fails
        """
        # Dispatch to appropriate builder method
        if self.topology_type == 'linear':
            unitary = self._build_linear()
        elif self.topology_type == 'loop':
            unitary = self._build_loop()
        elif self.topology_type == 'cross':
            unitary = self._build_cross()
        elif self.topology_type == 'random':
            unitary = self._build_random()
        elif self.topology_type == 'custom':
            unitary = self._build_custom()
        else:
            raise TopologyError(f"Unknown topology type: {self.topology_type}")
        
        # Verify unitarity
        if not verify_unitarity(unitary):
            raise TopologyError(
                f"Constructed topology is not unitary for type '{self.topology_type}'"
            )
        
        return unitary
    
    def _build_linear(self) -> np.ndarray:
        """
        Build linear topology: sequential chain of beam splitters.
        
        Structure:
        Layer 0: BS(0,1), BS(2,3), BS(4,5), ...
        Layer 1: BS(1,2), BS(3,4), BS(5,6), ...
        Layer 2: BS(0,1), BS(2,3), BS(4,5), ...
        ...
        
        Returns:
            Unitary matrix for linear topology
        """
        n_layers = self.topology_params.get('n_layers', self.n_modes - 1)
        
        # Start with identity
        unitary = np.eye(self.n_modes, dtype=np.complex128)
        
        # Apply layers of beam splitters
        for layer in range(n_layers):
            layer_unitary = np.eye(self.n_modes, dtype=np.complex128)
            
            # Determine offset for this layer (alternating pattern)
            offset = layer % 2
            
            # Apply beam splitters to pairs
            for i in range(offset, self.n_modes - 1, 2):
                bs_extended = create_extended_beam_splitter(self.n_modes, i, i + 1)
                layer_unitary = bs_extended @ layer_unitary
            
            # Compose with previous layers
            unitary = layer_unitary @ unitary
        
        return unitary
    
    def _build_loop(self) -> np.ndarray:
        """
        Build loop topology: cyclic connections with feedback.
        
        Structure:
        - Start with linear topology
        - Add feedback connection from last mode to first mode
        - Implement via phase shift and additional beam splitter layer
        
        Returns:
            Unitary matrix for loop topology
        """
        # Start with linear topology
        unitary = self._build_linear()
        
        # Add feedback phase
        feedback_phase = self.topology_params.get('feedback_phase', np.pi / 4)
        
        # Create phase shift for feedback
        phases = np.zeros(self.n_modes)
        phases[-1] = feedback_phase  # Phase on last mode before feedback
        
        from .phases import create_phase_shift
        phase_matrix = create_phase_shift(phases)
        
        # Apply phase shift
        unitary = phase_matrix @ unitary
        
        # Add final mixing layer to close the loop
        if self.n_modes >= 2:
            # Connect last mode back to first
            bs_feedback = create_extended_beam_splitter(self.n_modes, 0, self.n_modes - 1)
            unitary = bs_feedback @ unitary
        
        return unitary
    
    def _build_cross(self) -> np.ndarray:
        """
        Build cross topology: alternating cross-connections.
        
        Structure:
        Layer 0: BS(0,2), BS(1,3), BS(4,6), BS(5,7), ...
        Layer 1: BS(0,1), BS(2,3), BS(4,5), BS(6,7), ...
        Layer 2: BS(1,2), BS(3,4), BS(5,6), ...
        
        Returns:
            Unitary matrix for cross topology
        """
        n_layers = self.topology_params.get('n_layers', 3)
        
        # Start with identity
        unitary = np.eye(self.n_modes, dtype=np.complex128)
        
        for layer in range(n_layers):
            layer_unitary = np.eye(self.n_modes, dtype=np.complex128)
            
            if layer % 3 == 0:
                # Cross connections: (0,2), (1,3), (4,6), (5,7), ...
                for i in range(0, self.n_modes - 2, 4):
                    if i + 2 < self.n_modes:
                        bs = create_extended_beam_splitter(self.n_modes, i, i + 2)
                        layer_unitary = bs @ layer_unitary
                    if i + 3 < self.n_modes:
                        bs = create_extended_beam_splitter(self.n_modes, i + 1, i + 3)
                        layer_unitary = bs @ layer_unitary
            
            elif layer % 3 == 1:
                # Adjacent pairs: (0,1), (2,3), (4,5), ...
                for i in range(0, self.n_modes - 1, 2):
                    bs = create_extended_beam_splitter(self.n_modes, i, i + 1)
                    layer_unitary = bs @ layer_unitary
            
            else:
                # Offset pairs: (1,2), (3,4), (5,6), ...
                for i in range(1, self.n_modes - 1, 2):
                    bs = create_extended_beam_splitter(self.n_modes, i, i + 1)
                    layer_unitary = bs @ layer_unitary
            
            unitary = layer_unitary @ unitary
        
        return unitary
    
    def _build_random(self) -> np.ndarray:
        """
        Build random topology: random connections (reproducible with seed).
        
        Structure:
        - Multiple layers with random pairings
        - Each layer has random beam splitter connections
        - Reproducible via RNG seed
        
        Returns:
            Unitary matrix for random topology
        """
        n_layers = self.topology_params.get('n_layers', self.n_modes)
        
        # Start with identity
        unitary = np.eye(self.n_modes, dtype=np.complex128)
        
        for layer in range(n_layers):
            layer_unitary = np.eye(self.n_modes, dtype=np.complex128)
            
            # Create random pairing for this layer
            available_modes = list(range(self.n_modes))
            self.rng.shuffle(available_modes)
            
            # Pair up modes randomly
            pairs = []
            for i in range(0, len(available_modes) - 1, 2):
                pairs.append((available_modes[i], available_modes[i + 1]))
            
            # Apply beam splitters to pairs
            for port1, port2 in pairs:
                # Ensure port1 < port2
                if port1 > port2:
                    port1, port2 = port2, port1
                
                bs = create_extended_beam_splitter(self.n_modes, port1, port2)
                layer_unitary = bs @ layer_unitary
            
            unitary = layer_unitary @ unitary
        
        return unitary
    
    def _build_custom(self) -> np.ndarray:
        """
        Build custom topology from adjacency matrix.
        
        The adjacency matrix specifies which modes are connected by beam splitters.
        adjacency[i, j] = 1 indicates a beam splitter between modes i and j.
        
        Returns:
            Unitary matrix for custom topology
        
        Raises:
            TopologyError: If adjacency matrix is invalid
        """
        adjacency = self.topology_params['adjacency_matrix']
        
        # Convert to numpy array if needed
        if isinstance(adjacency, list):
            adjacency = np.array(adjacency)
        
        # Validate adjacency matrix
        if adjacency.shape != (self.n_modes, self.n_modes):
            raise TopologyError(
                f"Adjacency matrix shape {adjacency.shape} doesn't match "
                f"n_modes {self.n_modes}"
            )
        
        # Ensure symmetric
        if not np.allclose(adjacency, adjacency.T):
            raise TopologyError("Adjacency matrix must be symmetric")
        
        # Start with identity
        unitary = np.eye(self.n_modes, dtype=np.complex128)
        
        # Apply beam splitters for each connection
        # Process upper triangle to avoid duplicates
        for i in range(self.n_modes):
            for j in range(i + 1, self.n_modes):
                if adjacency[i, j] != 0:
                    # Apply beam splitter between modes i and j
                    bs = create_extended_beam_splitter(self.n_modes, i, j)
                    unitary = bs @ unitary
        
        return unitary


def create_topology_from_config(n_beam_splitters: int,
                               topology_type: str,
                               topology_params: Optional[Dict[str, Any]] = None,
                               seed: Optional[int] = None) -> np.ndarray:
    """
    Convenience function to create topology unitary from configuration.
    
    Args:
        n_beam_splitters: Number of beam splitters
        topology_type: Type of topology
        topology_params: Additional parameters
        seed: Random seed for reproducibility
    
    Returns:
        Unitary matrix for the specified topology
    
    Examples:
        >>> # Create linear topology with 3 BS (8 modes)
        >>> U = create_topology_from_config(3, 'linear')
        >>> U.shape
        (8, 8)
        
        >>> # Create random topology with seed
        >>> U = create_topology_from_config(4, 'random', seed=42)
        >>> U.shape
        (16, 16)
    """
    # Calculate number of modes
    # For simplicity, use 2 * n_beam_splitters as number of modes
    # This allows for various connection patterns
    n_modes = 2 * n_beam_splitters
    
    # Create RNG
    rng = np.random.default_rng(seed)
    
    # Build topology
    builder = TopologyBuilder(n_modes, topology_type, topology_params, rng)
    return builder.build_unitary()
