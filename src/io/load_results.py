"""
Module for loading experiment results from various formats.

Supports:
- CSV: Load results saved in CSV format
- NPZ: Load results from binary NumPy format
- JSON: Load metadata
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any, Optional


def load_results_csv(csv_path: str) -> pd.DataFrame:
    """
    Load experiment results from CSV file.
    
    The CSV contains JSON-encoded fields that are automatically parsed.
    
    Args:
        csv_path: Path to CSV file
    
    Returns:
        pandas DataFrame with results
    
    Raises:
        FileNotFoundError: If CSV file doesn't exist
    
    Examples:
        >>> df = load_results_csv('results/experiment_001/results.csv')
        >>> df.columns
        Index(['run_id', 'topology', 'seed', 'params', 'amplitudes', 
               'probabilities', 'metrics', ...])
    """
    csv_file = Path(csv_path)
    
    if not csv_file.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    
    # Load CSV
    df = pd.read_csv(csv_file)
    
    return df


def load_results_npz(npz_path: str) -> Dict[str, Any]:
    """
    Load experiment results from NPZ binary file.
    
    Args:
        npz_path: Path to NPZ file
    
    Returns:
        Dictionary with arrays:
        - 'amplitudes': Complex array (n_runs, n_modes)
        - 'probabilities': Float array (n_runs, n_modes)
        - 'metric_*': Individual metric arrays
        - 'config': Configuration dictionary
    
    Raises:
        FileNotFoundError: If NPZ file doesn't exist
    
    Examples:
        >>> data = load_results_npz('results/experiment_001/results.npz')
        >>> data['amplitudes'].shape
        (100, 8)
    """
    npz_file = Path(npz_path)
    
    if not npz_file.exists():
        raise FileNotFoundError(f"NPZ file not found: {npz_path}")
    
    # Load NPZ
    npz_data = np.load(npz_file, allow_pickle=True)
    
    # Convert to regular dict
    result = {}
    for key in npz_data.files:
        if key == 'config':
            # Parse JSON config
            result[key] = json.loads(str(npz_data[key]))
        else:
            result[key] = npz_data[key]
    
    return result


def load_metadata(metadata_path: str) -> Dict[str, Any]:
    """
    Load experiment metadata from JSON file.
    
    Args:
        metadata_path: Path to metadata JSON file
    
    Returns:
        Dictionary with metadata
    
    Raises:
        FileNotFoundError: If metadata file doesn't exist
    
    Examples:
        >>> metadata = load_metadata('results/experiment_001/results_metadata.json')
        >>> metadata['python_version']
        '3.10.0 ...'
    """
    metadata_file = Path(metadata_path)
    
    if not metadata_file.exists():
        raise FileNotFoundError(f"Metadata file not found: {metadata_path}")
    
    # Load JSON
    with open(metadata_file, 'r', encoding='utf-8') as f:
        metadata = json.load(f)
    
    return metadata


def parse_csv_json_fields(df: pd.DataFrame, 
                          fields: list = None) -> pd.DataFrame:
    """
    Parse JSON-encoded fields in CSV DataFrame.
    
    Args:
        df: DataFrame loaded from CSV
        fields: List of field names to parse (default: ['params', 'amplitudes', 
                'probabilities', 'metrics'])
    
    Returns:
        DataFrame with parsed JSON fields
    
    Examples:
        >>> df = load_results_csv('results.csv')
        >>> df = parse_csv_json_fields(df)
        >>> type(df['metrics'].iloc[0])
        <class 'dict'>
    """
    if fields is None:
        fields = ['params', 'amplitudes', 'probabilities', 'metrics']
    
    df = df.copy()
    
    for field in fields:
        if field in df.columns:
            df[field] = df[field].apply(json.loads)
    
    return df


def extract_metric_from_csv(df: pd.DataFrame, metric_name: str) -> np.ndarray:
    """
    Extract a specific metric from CSV DataFrame.
    
    Args:
        df: DataFrame with parsed metrics
        metric_name: Name of metric to extract
    
    Returns:
        Array of metric values
    
    Examples:
        >>> df = load_results_csv('results.csv')
        >>> df = parse_csv_json_fields(df)
        >>> entropy = extract_metric_from_csv(df, 'shannon_entropy')
        >>> entropy.shape
        (100,)
    """
    # Parse metrics if not already done
    if isinstance(df['metrics'].iloc[0], str):
        df = parse_csv_json_fields(df, ['metrics'])
    
    # Extract metric
    metric_values = df['metrics'].apply(lambda m: m.get(metric_name, np.nan))
    
    return np.array(metric_values)


def load_experiment_results(output_dir: str,
                           base_name: str = 'results',
                           format: str = 'auto') -> Dict[str, Any]:
    """
    Load experiment results from output directory.
    
    Automatically detects and loads available formats.
    
    Args:
        output_dir: Directory containing results
        base_name: Base name of result files
        format: Format to load ('auto', 'csv', 'npz', or 'both')
    
    Returns:
        Dictionary with loaded data:
        - 'csv': DataFrame if CSV exists
        - 'npz': Dict if NPZ exists
        - 'metadata': Metadata dict if exists
    
    Examples:
        >>> results = load_experiment_results('results/experiment_001')
        >>> 'csv' in results
        True
    """
    output_dir_path = Path(output_dir)
    
    if not output_dir_path.exists():
        raise FileNotFoundError(f"Output directory not found: {output_dir}")
    
    loaded_data = {}
    
    # Try to load CSV
    csv_path = output_dir_path / f'{base_name}.csv'
    if csv_path.exists() and format in ['auto', 'csv', 'both']:
        loaded_data['csv'] = load_results_csv(str(csv_path))
        loaded_data['csv'] = parse_csv_json_fields(loaded_data['csv'])
    
    # Try to load NPZ
    npz_path = output_dir_path / f'{base_name}.npz'
    if npz_path.exists() and format in ['auto', 'npz', 'both']:
        loaded_data['npz'] = load_results_npz(str(npz_path))
    
    # Try to load metadata
    metadata_path = output_dir_path / f'{base_name}_metadata.json'
    if metadata_path.exists():
        loaded_data['metadata'] = load_metadata(str(metadata_path))
    
    if not loaded_data:
        raise FileNotFoundError(
            f"No result files found in {output_dir} with base name '{base_name}'"
        )
    
    return loaded_data


def get_run_summary(output_dir: str, base_name: str = 'results') -> Dict[str, Any]:
    """
    Get a summary of experiment results.
    
    Args:
        output_dir: Directory containing results
        base_name: Base name of result files
    
    Returns:
        Dictionary with summary statistics
    
    Examples:
        >>> summary = get_run_summary('results/experiment_001')
        >>> summary['n_runs']
        100
    """
    # Load results
    results = load_experiment_results(output_dir, base_name)
    
    summary = {}
    
    # Get info from CSV if available
    if 'csv' in results:
        df = results['csv']
        summary['n_runs'] = len(df)
        summary['topology'] = df['topology'].iloc[0] if len(df) > 0 else None
        
        # Get metric statistics
        if 'metrics' in df.columns:
            metrics_df = pd.DataFrame(df['metrics'].tolist())
            summary['metrics_mean'] = metrics_df.mean().to_dict()
            summary['metrics_std'] = metrics_df.std().to_dict()
    
    # Get info from NPZ if available
    elif 'npz' in results:
        npz_data = results['npz']
        summary['n_runs'] = npz_data['amplitudes'].shape[0]
        summary['n_modes'] = npz_data['amplitudes'].shape[1]
    
    # Add metadata info
    if 'metadata' in results:
        summary['timestamp'] = results['metadata'].get('timestamp')
        summary['python_version'] = results['metadata'].get('python_version')
    
    return summary
