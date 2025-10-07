"""
Experiments module for photonic simulations.

This module contains implementations of various photonic experiments:
- Single photon experiments
- Multi-photon experiments (Hong-Ou-Mandel, Boson Sampling)
- Metrics calculations
"""

from .single_photon import SinglePhotonExperiment, ExperimentResult
from .multi_photon import (
    MultiPhotonExperiment,
    MultiPhotonResult,
    run_hong_ou_mandel_experiment,
    run_boson_sampling_experiment,
    generate_fock_basis,
)
from .metrics import (
    compute_shannon_entropy,
    compute_geometric_phase,
    compute_kl_divergence,
    compute_fidelity,
)

__all__ = [
    'SinglePhotonExperiment',
    'ExperimentResult',
    'MultiPhotonExperiment',
    'MultiPhotonResult',
    'run_hong_ou_mandel_experiment',
    'run_boson_sampling_experiment',
    'generate_fock_basis',
    'compute_shannon_entropy',
    'compute_geometric_phase',
    'compute_kl_divergence',
    'compute_fidelity',
]
