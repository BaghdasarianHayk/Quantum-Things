#!/usr/bin/env python
"""
Script to generate example outputs for documentation.

This script runs small example experiments and saves the results
to demonstrate the output formats.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
from src.config import ExperimentConfig
from src.optics.topology_builder import TopologyBuilder
from src.experiments.single_photon import SinglePhotonExperiment
from src.io.save_results import save_all_formats

def generate_example_1():
    """Example 1: Linear topology, 3 BS, no noise."""
    print("Generating Example 1: Linear topology, 3 BS, no noise...")
    
    config = ExperimentConfig(
        n_beam_splitters=3,
        topology_type='linear',
        n_runs=5,
        seed=42,
        output_dir='examples/example_1_linear',
        save_csv=True,
        save_npz=True
    )
    
    results = []
    for run_id in range(config.n_runs):
        seed = config.seed + run_id
        rng = np.random.default_rng(seed)
        
        n_modes = 2 * config.n_beam_splitters
        builder = TopologyBuilder(n_modes, config.topology_type, config.topology_params, rng)
        experiment = SinglePhotonExperiment(builder, {}, rng)
        result = experiment.run()
        result.metadata['run_id'] = run_id
        result.metadata['seed'] = seed
        results.append(result)
    
    save_all_formats(results, config.output_dir, config, 'results')
    print(f"  Saved {len(results)} results to {config.output_dir}")

def generate_example_2():
    """Example 2: Loop topology, 4 BS, phase noise 0.1."""
    print("Generating Example 2: Loop topology, 4 BS, phase noise 0.1...")
    
    config = ExperimentConfig(
        n_beam_splitters=4,
        topology_type='loop',
        phase_noise_std=0.1,
        n_runs=10,
        seed=42,
        output_dir='examples/example_2_loop_noise',
        save_csv=True,
        save_npz=True
    )
    
    results = []
    for run_id in range(config.n_runs):
        seed = config.seed + run_id
        rng = np.random.default_rng(seed)
        
        n_modes = 2 * config.n_beam_splitters
        builder = TopologyBuilder(n_modes, config.topology_type, config.topology_params, rng)
        noise_params = {'phase_noise_std': config.phase_noise_std}
        experiment = SinglePhotonExperiment(builder, noise_params, rng)
        result = experiment.run()
        result.metadata['run_id'] = run_id
        result.metadata['seed'] = seed
        results.append(result)
    
    save_all_formats(results, config.output_dir, config, 'results')
    print(f"  Saved {len(results)} results to {config.output_dir}")

def generate_example_3():
    """Example 3: Cross topology, 3 BS, no noise."""
    print("Generating Example 3: Cross topology, 3 BS, no noise...")
    
    config = ExperimentConfig(
        n_beam_splitters=3,
        topology_type='cross',
        n_runs=5,
        seed=42,
        output_dir='examples/example_3_cross',
        save_csv=True,
        save_npz=True
    )
    
    results = []
    for run_id in range(config.n_runs):
        seed = config.seed + run_id
        rng = np.random.default_rng(seed)
        
        n_modes = 2 * config.n_beam_splitters
        builder = TopologyBuilder(n_modes, config.topology_type, config.topology_params, rng)
        experiment = SinglePhotonExperiment(builder, {}, rng)
        result = experiment.run()
        result.metadata['run_id'] = run_id
        result.metadata['seed'] = seed
        results.append(result)
    
    save_all_formats(results, config.output_dir, config, 'results')
    print(f"  Saved {len(results)} results to {config.output_dir}")

def main():
    """Generate all examples."""
    print("=" * 60)
    print("Generating Example Outputs")
    print("=" * 60)
    
    generate_example_1()
    generate_example_2()
    generate_example_3()
    
    print("\n" + "=" * 60)
    print("All examples generated successfully!")
    print("=" * 60)
    print("\nExample files created in examples/ directory:")
    print("  - example_1_linear/")
    print("  - example_2_loop_noise/")
    print("  - example_3_cross/")

if __name__ == '__main__':
    main()
