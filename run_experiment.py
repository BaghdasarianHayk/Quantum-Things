#!/usr/bin/env python
"""
CLI script for running photonic topology experiments.

This script provides a command-line interface for running single-photon
experiments with various topologies and noise configurations.
"""

import argparse
import sys
from pathlib import Path
import numpy as np
from tqdm import tqdm
from joblib import Parallel, delayed

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import ExperimentConfig, ConfigurationError
from src.optics.topology_builder import TopologyBuilder
from src.experiments.single_photon import SinglePhotonExperiment
from src.io.save_results import save_all_formats


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Run photonic topology experiments',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    # Configuration file
    parser.add_argument(
        '--config',
        type=str,
        help='Path to JSON configuration file (overrides other arguments)'
    )
    
    # Topology parameters
    parser.add_argument(
        '--topology',
        type=str,
        default='linear',
        choices=['linear', 'loop', 'cross', 'random', 'custom'],
        help='Topology type'
    )
    parser.add_argument(
        '--n_bs',
        type=int,
        default=3,
        help='Number of beam splitters'
    )
    
    # Noise parameters
    parser.add_argument(
        '--phase_noise',
        type=float,
        default=0.0,
        help='Phase noise standard deviation (radians)'
    )
    parser.add_argument(
        '--polarization_noise',
        type=float,
        default=0.0,
        help='Polarization noise standard deviation (radians)'
    )
    
    # Experiment parameters
    parser.add_argument(
        '--n_runs',
        type=int,
        default=1,
        help='Number of independent runs'
    )
    parser.add_argument(
        '--seed',
        type=int,
        default=42,
        help='Random seed for reproducibility'
    )
    
    # Execution parameters
    parser.add_argument(
        '--parallel',
        action='store_true',
        help='Enable parallel execution'
    )
    parser.add_argument(
        '--n_jobs',
        type=int,
        default=-1,
        help='Number of parallel jobs (-1 for all cores)'
    )
    
    # Output parameters
    parser.add_argument(
        '--out_dir',
        type=str,
        default='results',
        help='Output directory for results'
    )
    parser.add_argument(
        '--save_plots',
        action='store_true',
        help='Generate and save visualization plots'
    )
    parser.add_argument(
        '--no_csv',
        action='store_true',
        help='Disable CSV output'
    )
    parser.add_argument(
        '--no_npz',
        action='store_true',
        help='Disable NPZ output'
    )
    
    return parser.parse_args()


def create_config_from_args(args) -> ExperimentConfig:
    """
    Create ExperimentConfig from command line arguments.
    
    Args:
        args: Parsed command line arguments
    
    Returns:
        ExperimentConfig instance
    """
    # If config file provided, load from file
    if args.config:
        try:
            config = ExperimentConfig.from_json(args.config)
            print(f"Loaded configuration from {args.config}")
            return config
        except Exception as e:
            print(f"Error loading config file: {e}")
            sys.exit(1)
    
    # Otherwise, create from command line arguments
    config = ExperimentConfig(
        n_beam_splitters=args.n_bs,
        topology_type=args.topology,
        phase_noise_std=args.phase_noise,
        polarization_noise_std=args.polarization_noise,
        n_runs=args.n_runs,
        seed=args.seed,
        parallel=args.parallel,
        n_jobs=args.n_jobs,
        output_dir=args.out_dir,
        save_csv=not args.no_csv,
        save_npz=not args.no_npz,
        save_plots=args.save_plots,
    )
    
    return config


def run_single_experiment(run_id: int, config: ExperimentConfig) -> tuple:
    """
    Run a single experiment.
    
    Args:
        run_id: Run identifier
        config: Experiment configuration
    
    Returns:
        Tuple of (run_id, result)
    """
    # Create RNG with unique seed for this run
    seed = config.seed + run_id
    rng = np.random.default_rng(seed)
    
    # Calculate number of modes
    n_modes = 2 * config.n_beam_splitters
    
    # Create topology builder
    topology_builder = TopologyBuilder(
        n_modes=n_modes,
        topology_type=config.topology_type,
        topology_params=config.topology_params,
        rng=rng
    )
    
    # Create noise parameters
    noise_params = {
        'phase_noise_std': config.phase_noise_std,
        'polarization_noise_std': config.polarization_noise_std,
        'local_perturbations': config.local_perturbations,
    }
    
    # Create and run experiment
    experiment = SinglePhotonExperiment(
        topology_builder=topology_builder,
        noise_params=noise_params,
        rng=rng
    )
    
    result = experiment.run(initial_mode=0)
    
    # Add run_id to metadata
    result.metadata['run_id'] = run_id
    result.metadata['seed'] = seed
    
    return run_id, result


def main():
    """Main execution function."""
    # Parse arguments
    args = parse_arguments()
    
    # Create configuration
    try:
        config = create_config_from_args(args)
    except ConfigurationError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)
    
    # Print configuration
    print("=" * 60)
    print("Photonic Topology Experiment")
    print("=" * 60)
    print(f"Topology: {config.topology_type}")
    print(f"Beam splitters: {config.n_beam_splitters}")
    print(f"Modes: {2 * config.n_beam_splitters}")
    print(f"Phase noise: {config.phase_noise_std:.4f} rad")
    print(f"Polarization noise: {config.polarization_noise_std:.4f} rad")
    print(f"Number of runs: {config.n_runs}")
    print(f"Seed: {config.seed}")
    print(f"Parallel: {config.parallel}")
    if config.parallel:
        print(f"Jobs: {config.n_jobs if config.n_jobs > 0 else 'all cores'}")
    print(f"Output directory: {config.output_dir}")
    print("=" * 60)
    
    # Run experiments
    results = []
    
    if config.parallel and config.n_runs > 1:
        # Parallel execution
        print(f"\nRunning {config.n_runs} experiments in parallel...")
        
        parallel_results = Parallel(n_jobs=config.n_jobs)(
            delayed(run_single_experiment)(run_id, config)
            for run_id in tqdm(range(config.n_runs), desc="Running experiments")
        )
        
        # Sort by run_id and extract results
        parallel_results.sort(key=lambda x: x[0])
        results = [r[1] for r in parallel_results]
    
    else:
        # Sequential execution
        print(f"\nRunning {config.n_runs} experiments sequentially...")
        
        for run_id in tqdm(range(config.n_runs), desc="Running experiments"):
            _, result = run_single_experiment(run_id, config)
            results.append(result)
    
    # Save results
    print("\nSaving results...")
    saved_files = save_all_formats(results, config.output_dir, config)
    
    print("\nResults saved:")
    for format_name, file_path in saved_files.items():
        print(f"  {format_name}: {file_path}")
    
    # Print summary statistics
    print("\n" + "=" * 60)
    print("Summary Statistics")
    print("=" * 60)
    
    # Compute average metrics
    if results:
        metric_names = list(results[0].metrics.keys())
        
        for metric_name in metric_names:
            values = [r.metrics[metric_name] for r in results]
            mean_val = np.mean(values)
            std_val = np.std(values)
            print(f"{metric_name}:")
            print(f"  Mean: {mean_val:.6f}")
            print(f"  Std:  {std_val:.6f}")
        
        # Print probability distribution statistics
        all_probs = np.array([r.probabilities for r in results])
        mean_probs = np.mean(all_probs, axis=0)
        std_probs = np.std(all_probs, axis=0)
        
        print(f"\nOutput probability distribution (mean ± std):")
        for i, (mean_p, std_p) in enumerate(zip(mean_probs, std_probs)):
            print(f"  Mode {i}: {mean_p:.4f} ± {std_p:.4f}")
    
    print("\n" + "=" * 60)
    print("Experiment completed successfully!")
    print("=" * 60)


if __name__ == '__main__':
    main()
