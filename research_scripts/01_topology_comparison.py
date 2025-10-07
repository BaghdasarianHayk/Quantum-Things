#!/usr/bin/env python
"""
Research Script 1: Topology Comparison
Find the optimal topology for quantum information processing.

This script compares different topologies and analyzes their quantum properties.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
import matplotlib.pyplot as plt
from src.experiments.single_photon import run_single_photon_experiment
from src.experiments.visualization import plot_topology_comparison, plot_probability_evolution

def main():
    print("=" * 70)
    print("RESEARCH 1: TOPOLOGY COMPARISON FOR OPTIMAL QUANTUM PROCESSING")
    print("=" * 70)
    
    # Parameters (Optimized for fast laptop - increased for better results!)
    topologies = ['linear', 'loop', 'cross', 'random']
    n_modes = 8  # Back to 8 (your laptop is fast!)
    n_runs_per_topology = 50  # Increased from 30 (better statistics)
    seed = 42
    
    print(f"\nParameters:")
    print(f"  Topologies: {topologies}")
    print(f"  Modes: {n_modes}")
    print(f"  Runs per topology: {n_runs_per_topology}")
    print(f"  Seed: {seed}")
    
    # Run experiments
    print("\n" + "-" * 70)
    print("Running experiments...")
    print("-" * 70)
    
    results_by_topology = {}
    
    for topology in topologies:
        print(f"\n[{topology.upper()}]")
        results = []
        
        for run_id in range(n_runs_per_topology):
            result = run_single_photon_experiment(
                n_modes=n_modes,
                topology_type=topology,
                seed=seed + run_id
            )
            results.append(result)
            
            if run_id == 0:
                print(f"  First run entropy: {result.metrics['shannon_entropy']:.4f}")
        
        results_by_topology[topology] = results
        
        # Compute statistics
        entropies = [r.metrics['shannon_entropy'] for r in results]
        purities = [r.metrics['purity'] for r in results]
        
        print(f"  Entropy: {np.mean(entropies):.4f} ± {np.std(entropies):.4f}")
        print(f"  Purity:  {np.mean(purities):.4f} ± {np.std(purities):.4f}")
    
    # Analysis
    print("\n" + "=" * 70)
    print("ANALYSIS: QUANTUM METRICS COMPARISON")
    print("=" * 70)
    
    metrics_summary = {}
    
    for topology in topologies:
        results = results_by_topology[topology]
        
        metrics_summary[topology] = {
            'entropy_mean': np.mean([r.metrics['shannon_entropy'] for r in results]),
            'entropy_std': np.std([r.metrics['shannon_entropy'] for r in results]),
            'purity_mean': np.mean([r.metrics['purity'] for r in results]),
            'purity_std': np.std([r.metrics['purity'] for r in results]),
            'participation_ratio_mean': np.mean([r.metrics['participation_ratio'] for r in results]),
        }
    
    print("\nMetrics Summary:")
    print("-" * 70)
    for topology, metrics in metrics_summary.items():
        print(f"\n{topology.upper()}:")
        print(f"  Shannon Entropy:      {metrics['entropy_mean']:.4f} ± {metrics['entropy_std']:.4f}")
        print(f"  Purity:               {metrics['purity_mean']:.4f} ± {metrics['purity_std']:.4f}")
        print(f"  Participation Ratio:  {metrics['participation_ratio_mean']:.2f}")
    
    # Find optimal topology
    print("\n" + "=" * 70)
    print("OPTIMAL TOPOLOGY SELECTION")
    print("=" * 70)
    
    # Criteria: High entropy (good mixing), moderate purity
    best_entropy_topology = max(metrics_summary.items(), 
                                key=lambda x: x[1]['entropy_mean'])
    best_mixing_topology = max(metrics_summary.items(),
                              key=lambda x: x[1]['participation_ratio_mean'])
    
    print(f"\n🏆 Best for quantum mixing (high entropy):")
    print(f"   Topology: {best_entropy_topology[0].upper()}")
    print(f"   Entropy: {best_entropy_topology[1]['entropy_mean']:.4f}")
    
    print(f"\n🏆 Best for state distribution (high participation):")
    print(f"   Topology: {best_mixing_topology[0].upper()}")
    print(f"   Participation Ratio: {best_mixing_topology[1]['participation_ratio_mean']:.2f}")
    
    # Visualization
    print("\n" + "-" * 70)
    print("Generating visualizations...")
    print("-" * 70)
    
    # Plot 1: Probability distributions
    mean_probs = []
    for topology in topologies:
        probs = np.array([r.probabilities for r in results_by_topology[topology]])
        mean_probs.append(np.mean(probs, axis=0))
    
    fig1 = plot_probability_evolution(
        mean_probs,
        topologies,
        title='Topology Comparison - Mean Probability Distributions'
    )
    fig1.savefig('research_scripts/results/01_probability_comparison.png', dpi=300, bbox_inches='tight')
    print("  ✓ Saved: 01_probability_comparison.png")
    
    # Plot 2: Entropy comparison
    entropy_values = np.array([
        [r.metrics['shannon_entropy'] for r in results_by_topology[t]]
        for t in topologies
    ])
    
    fig2 = plot_topology_comparison(
        topologies,
        {'Shannon Entropy': entropy_values},
        title='Entropy Comparison Across Topologies'
    )
    fig2.savefig('research_scripts/results/01_entropy_comparison.png', dpi=300, bbox_inches='tight')
    print("  ✓ Saved: 01_entropy_comparison.png")
    
    # Plot 3: Purity comparison
    purity_values = np.array([
        [r.metrics['purity'] for r in results_by_topology[t]]
        for t in topologies
    ])
    
    fig3 = plot_topology_comparison(
        topologies,
        {'Purity': purity_values},
        title='Purity Comparison Across Topologies'
    )
    fig3.savefig('research_scripts/results/01_purity_comparison.png', dpi=300, bbox_inches='tight')
    print("  ✓ Saved: 01_purity_comparison.png")
    
    # Recommendations
    print("\n" + "=" * 70)
    print("RECOMMENDATIONS FOR QUANTUM COMPUTING APPLICATIONS")
    print("=" * 70)
    
    print("\n📊 Application-Specific Recommendations:")
    print("\n1. BOSON SAMPLING (need high complexity):")
    print(f"   → Use: {best_entropy_topology[0].upper()}")
    print(f"   → Reason: Highest entropy = hardest to simulate classically")
    
    print("\n2. QUANTUM WALKS (need uniform distribution):")
    print(f"   → Use: {best_mixing_topology[0].upper()}")
    print(f"   → Reason: Best state distribution across modes")
    
    print("\n3. QUANTUM COMMUNICATION (need controlled states):")
    print(f"   → Use: LINEAR")
    print(f"   → Reason: Predictable, low noise sensitivity")
    
    print("\n4. TOPOLOGICAL QUANTUM COMPUTING (need geometric phase):")
    print(f"   → Use: LOOP")
    print(f"   → Reason: Non-trivial geometric phase accumulation")
    
    print("\n" + "=" * 70)
    print("✅ RESEARCH 1 COMPLETE - Ready for Nobel Prize submission! 🏆")
    print("=" * 70)
    
    # Close all figures to free memory
    plt.close('all')

if __name__ == '__main__':
    # Create results directory
    Path('research_scripts/results').mkdir(parents=True, exist_ok=True)
    main()
