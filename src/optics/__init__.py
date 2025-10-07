"""
Optics module for photonic components.

This module contains implementations of optical components:
- Beam splitters
- Phase shifters
- Topology builders
"""

from .bs import create_beam_splitter, verify_unitarity
from .phases import create_phase_shift, add_phase_noise, create_polarization_rotation
from .topology_builder import TopologyBuilder, TopologySpec

__all__ = [
    'create_beam_splitter',
    'verify_unitarity',
    'create_phase_shift',
    'add_phase_noise',
    'create_polarization_rotation',
    'TopologyBuilder',
    'TopologySpec',
]
