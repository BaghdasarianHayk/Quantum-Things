"""
Module for saving experiment results to various formats.

Supports:
- CSV: Human-readable format with JSON-encoded complex data
- NPZ: Binary NumPy format for large arrays
- JSON: Metadata and configuration
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any
import sys
import datetime

from ..experiments.single_photon import ExperimentResult
from ..config import ExperimentConfig


def save_results_csv(results: List[ExperimentResult],
                    output_path: str,
                    config: ExperimentConfig) -> None:
    """
    Save experiment results to CSV format.
    
    CSV columns:
    - run_id: Run identifier (0, 1, 2, ...)
    - topology: Topology type
    - seed: Random seed used
    - params: JSON string with experiment parameters
    - amplitudes: JSON string with complex amplitudes (as [real, imag] pairs)
    - probabilities: JSON string with probability array
    - metrics: JSON string with all computed metrics
    
    Args:
        results: List of ExperimentResult objects
        output_path: Path to output CSV file
        config: Experiment configuration
    """
    # Create output directory if needed
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Prepare data for DataFrame
    rows = []
    
    for run_id, result in enumerate(results):
        # Convert complex amplitudes to list of [real, imag] pairs
        amplitudes_list = [
            [float(amp.real), float(amp.imag)]
            for amp in result.amplitudes
        ]
        
        # Convert probabilities to list
        probabilities_list = [float(p) for p in result.probabilities]
        
        # Create row
        row = {
            'run_id': run_id,
            'topology': config.topology_type,
            'seed': config.seed + run_id,  # Increment seed for each run
            'params': json.dumps({
                'n_beam_splitters': config.n_beam_splitters,
                'phase_noise_std': config.phase_noise_std,
                'polarization_noise_std': config.polarization_noise_std,
                'topology_params': config.topology_params,
            }),
            'amplitudes': json.dumps(amplitudes_list),
            'probabilities': json.dumps(probabilities_list),
            'metrics': json.dumps(result.metrics),
        }
        
        # Add metadata fields
        if result.metadata:
            row['timestamp'] = result.metadata.get('timestamp', '')
            row['n_modes'] = result.metadata.get('n_modes', 0)
        
        rows.append(row)
    
    # Create DataFrame and save
    df = pd.DataFrame(rows)
    df.to_csv(output_file, index=False)
    
    print(f"Saved {len(results)} results to {output_path}")


def save_results_npz(results: List[ExperimentResult],
                    output_path: str,
                    config: ExperimentConfig) -> None:
    """
    Save experiment results to NPZ binary format.
    
    NPZ structure:
    - amplitudes: Complex array of shape (n_runs, n_modes)
    - probabilities: Float array of shape (n_runs, n_modes)
    - metrics_*: Individual arrays for each metric
    - config: JSON string with configuration
    
    Args:
        results: List of ExperimentResult objects
        output_path: Path to output NPZ file
        config: Experiment configuration
    """
    # Create output directory if needed
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Stack arrays
    amplitudes = np.array([r.amplitudes for r in results])
    probabilities = np.array([r.probabilities for r in results])
    
    # Collect metrics
    metrics_dict = {}
    if results:
        # Get all metric names from first result
        metric_names = list(results[0].metrics.keys())
        
        for metric_name in metric_names:
            metric_values = np.array([
                r.metrics.get(metric_name, np.nan)
                for r in results
            ])
            metrics_dict[f'metric_{metric_name}'] = metric_values
    
    # Save to NPZ
    np.savez_compressed(
        output_file,
        amplitudes=amplitudes,
        probabilities=probabilities,
        config=json.dumps(config.to_dict()),
        **metrics_dict
    )
    
    print(f"Saved {len(results)} results to {output_path}")


def save_metadata(config: ExperimentConfig,
                 output_path: str,
                 additional_info: Dict[str, Any] = None) -> None:
    """
    Save experiment metadata to JSON file.
    
    Metadata includes:
    - Python version
    - Library versions (numpy, scipy, pandas, matplotlib)
    - Timestamp
    - Configuration parameters
    - Additional custom information
    
    Args:
        config: Experiment configuration
        output_path: Path to output JSON file
        additional_info: Additional metadata to include
    """
    # Create output directory if needed
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Collect library versions
    import numpy
    import scipy
    import pandas
    import matplotlib
    
    metadata = {
        'timestamp': datetime.datetime.now().isoformat(),
        'python_version': sys.version,
        'library_versions': {
            'numpy': numpy.__version__,
            'scipy': scipy.__version__,
            'pandas': pandas.__version__,
            'matplotlib': matplotlib.__version__,
        },
        'configuration': config.to_dict(),
    }
    
    # Add additional info if provided
    if additional_info:
        metadata['additional_info'] = additional_info
    
    # Save to JSON
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"Saved metadata to {output_path}")


def save_all_formats(results: List[ExperimentResult],
                    output_dir: str,
                    config: ExperimentConfig,
                    base_name: str = 'results') -> Dict[str, str]:
    """
    Save results in all available formats.
    
    Args:
        results: List of ExperimentResult objects
        output_dir: Output directory
        config: Experiment configuration
        base_name: Base name for output files
    
    Returns:
        Dictionary mapping format names to file paths
    """
    output_dir_path = Path(output_dir)
    output_dir_path.mkdir(parents=True, exist_ok=True)
    
    saved_files = {}
    
    # Save CSV if enabled
    if config.save_csv:
        csv_path = output_dir_path / f'{base_name}.csv'
        save_results_csv(results, str(csv_path), config)
        saved_files['csv'] = str(csv_path)
    
    # Save NPZ if enabled
    if config.save_npz:
        npz_path = output_dir_path / f'{base_name}.npz'
        save_results_npz(results, str(npz_path), config)
        saved_files['npz'] = str(npz_path)
    
    # Always save metadata
    metadata_path = output_dir_path / f'{base_name}_metadata.json'
    save_metadata(config, str(metadata_path))
    saved_files['metadata'] = str(metadata_path)
    
    return saved_files
