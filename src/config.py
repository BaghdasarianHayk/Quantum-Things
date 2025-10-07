"""
Configuration module for photonic topology experiments.

This module provides the ExperimentConfig dataclass for managing all
experiment parameters including topology, noise, execution, and output settings.
"""

import json
from dataclasses import dataclass, field, asdict
from typing import Optional, Dict, Any
from pathlib import Path


class ConfigurationError(Exception):
    """Exception raised for invalid configuration parameters."""
    pass


@dataclass
class ExperimentConfig:
    """
    Configuration for photonic topology experiments.
    
    Attributes:
        Topology parameters:
            n_beam_splitters: Number of beam splitters in the circuit
            topology_type: Type of topology ('linear', 'loop', 'cross', 'random', 'custom')
            topology_params: Additional topology-specific parameters
            custom_adjacency: Custom adjacency matrix for 'custom' topology (as nested list)
        
        Noise parameters:
            phase_noise_std: Standard deviation of phase noise (radians)
            polarization_noise_std: Standard deviation of polarization rotation noise (radians)
            local_perturbations: Dict mapping channel indices to perturbation parameters
        
        Experiment parameters:
            n_runs: Number of independent experimental runs
            seed: Random seed for reproducibility
            parallel: Enable parallel execution
            n_jobs: Number of parallel jobs (-1 for all cores)
        
        Output parameters:
            output_dir: Directory for saving results
            save_csv: Save results in CSV format
            save_npz: Save results in NPZ binary format
            save_plots: Generate and save visualization plots
    """
    
    # Topology parameters
    n_beam_splitters: int = 3
    topology_type: str = 'linear'
    topology_params: Dict[str, Any] = field(default_factory=dict)
    custom_adjacency: Optional[list] = None
    
    # Noise parameters
    phase_noise_std: float = 0.0
    polarization_noise_std: float = 0.0
    local_perturbations: Dict[int, Dict[str, float]] = field(default_factory=dict)
    
    # Experiment parameters
    n_runs: int = 1
    seed: int = 42
    parallel: bool = False
    n_jobs: int = -1
    
    # Output parameters
    output_dir: str = 'results'
    save_csv: bool = True
    save_npz: bool = True
    save_plots: bool = False
    
    def validate(self) -> None:
        """
        Validate configuration parameters.
        
        Raises:
            ConfigurationError: If any parameter is invalid
        """
        # Validate topology parameters
        if self.n_beam_splitters < 1:
            raise ConfigurationError(
                f"n_beam_splitters must be >= 1, got {self.n_beam_splitters}"
            )
        
        valid_topologies = ['linear', 'loop', 'cross', 'random', 'custom']
        if self.topology_type not in valid_topologies:
            raise ConfigurationError(
                f"topology_type must be one of {valid_topologies}, got '{self.topology_type}'"
            )
        
        if self.topology_type == 'custom' and self.custom_adjacency is None:
            raise ConfigurationError(
                "custom_adjacency must be provided when topology_type is 'custom'"
            )
        
        # Validate noise parameters
        if self.phase_noise_std < 0:
            raise ConfigurationError(
                f"phase_noise_std must be >= 0, got {self.phase_noise_std}"
            )
        
        if self.polarization_noise_std < 0:
            raise ConfigurationError(
                f"polarization_noise_std must be >= 0, got {self.polarization_noise_std}"
            )
        
        # Validate experiment parameters
        if self.n_runs < 1:
            raise ConfigurationError(
                f"n_runs must be >= 1, got {self.n_runs}"
            )
        
        if self.n_jobs < -1 or self.n_jobs == 0:
            raise ConfigurationError(
                f"n_jobs must be -1 or positive integer, got {self.n_jobs}"
            )
        
        # Validate output parameters
        if not self.save_csv and not self.save_npz:
            raise ConfigurationError(
                "At least one of save_csv or save_npz must be True"
            )
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert configuration to dictionary.
        
        Returns:
            Dictionary representation of configuration
        """
        return asdict(self)
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'ExperimentConfig':
        """
        Create configuration from dictionary.
        
        Args:
            config_dict: Dictionary with configuration parameters
        
        Returns:
            ExperimentConfig instance
        
        Raises:
            ConfigurationError: If configuration is invalid
        """
        # Filter out keys that are not in the dataclass
        valid_keys = {f.name for f in cls.__dataclass_fields__.values()}
        filtered_dict = {k: v for k, v in config_dict.items() if k in valid_keys}
        
        config = cls(**filtered_dict)
        config.validate()
        return config
    
    @classmethod
    def from_json(cls, json_path: str) -> 'ExperimentConfig':
        """
        Load configuration from JSON file.
        
        Args:
            json_path: Path to JSON configuration file
        
        Returns:
            ExperimentConfig instance
        
        Raises:
            ConfigurationError: If file not found or configuration is invalid
            json.JSONDecodeError: If JSON is malformed
        """
        path = Path(json_path)
        
        if not path.exists():
            raise ConfigurationError(f"Configuration file not found: {json_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            config_dict = json.load(f)
        
        return cls.from_dict(config_dict)
    
    def to_json(self, json_path: str, indent: int = 2) -> None:
        """
        Save configuration to JSON file.
        
        Args:
            json_path: Path to save JSON configuration
            indent: JSON indentation level
        """
        path = Path(json_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=indent)
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        self.validate()


# Example configurations for common use cases
def get_default_config() -> ExperimentConfig:
    """Get default configuration for quick testing."""
    return ExperimentConfig()


def get_noise_study_config(n_bs: int = 4, n_runs: int = 50) -> ExperimentConfig:
    """
    Get configuration for noise sensitivity study.
    
    Args:
        n_bs: Number of beam splitters
        n_runs: Number of runs
    
    Returns:
        ExperimentConfig for noise study
    """
    return ExperimentConfig(
        n_beam_splitters=n_bs,
        topology_type='loop',
        phase_noise_std=0.1,
        n_runs=n_runs,
        parallel=True,
        save_plots=True,
    )


def get_topology_comparison_config(n_bs: int = 3, n_runs: int = 10) -> ExperimentConfig:
    """
    Get configuration for comparing different topologies.
    
    Args:
        n_bs: Number of beam splitters
        n_runs: Number of runs per topology
    
    Returns:
        ExperimentConfig for topology comparison
    """
    return ExperimentConfig(
        n_beam_splitters=n_bs,
        topology_type='linear',  # Will be changed for each topology
        n_runs=n_runs,
        save_csv=True,
        save_npz=True,
        save_plots=True,
    )
