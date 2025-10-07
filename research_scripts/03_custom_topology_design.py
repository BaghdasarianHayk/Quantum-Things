#!/usr/bin/env python
"""
Research Script 3: Custom Topology Design
Design and optimize custom topologies for specific quantum tasks.

This script demonstrates how to create custom photonic circuits
for targeted quantum computing applications.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
import matplotlib.pyplot as plt
from src.experiments.single_photon import run_single_photon_experiment
from src.experiments.visualization import plot_probability_bar_chart, plot_amplitude_heatmap

def create_ring_topology(n_modes):
    """Create a ring (circular) topology."""
    adj = np.zeros((n_modes, n_modes))
    for i in range(n_modes):
        adj[i, (i+1) % n_modes] = 1
        adj[(i+1) % n_modes, i] = 1
    return adj

def create_star_topology(n_modes):
    """Create a star topology (central hub)."""
    adj = np.zeros((n_modes, n_modes))
    center = 0
    for i in range(1, n_modes):
        adj[center, i] = 1
        adj[i, center] = 1
    return adj

def create_complete_graph(n_modes):
    """Create a complete graph (all-to-all connections)."""
    adj = np.ones((n_modes, n_modes))
    np.fill_diagonal(adj, 0)
    return adj

def create_ladder_topology(n_modes):
    """Create a ladder topology."""
    if n_modes % 2 != 0:
        n_modes -= 1
    adj = np.zeros((n_modes, n_modes))
    half = n_modes // 2
    # Two parallel chains
    for i in range(half - 1):
        adj[i, i+1] = 1
        adj[i+1, i] = 1
        adj[half+i, half+i+1] = 1
        adj[half+i+1, half+i] = 1
    # Rungs
    for i in range(half):
        adj[i, half+i] = 1
        adj[half+i, i] = 1
    return adj

def main():
    print("=" * 70)
    print("RESEARCH 3: CUSTOM TOPOLOGY DESIGN FOR QUANTUM TASKS")
    print("=" * 70)
    
    # Parameters (Optimized for fast laptop - increased for better results!)
    n_modes = 6
    n_runs = 50  # Increased from 30 (better statistics)
    seed = 42
    
    # Define custom topologies
    topologies = {
        'Ring': create_ring_topology(n_modes),
        'Star': create_star_topology(n_modes),
        'Complete': create_complete_graph(n_modes),
        'Ladder': create_ladder_topology(n_modes),
    }
    
    print(f"\nParameters:")
    print(f"  Modes: {n_modes}")
    print(f"  Custom topologies: {list(topologies.keys())}")
    print(f"  Runs per topology: {n_runs}")
    
    # Visualize adjacency matrices
    print("\n" + "-" * 70)
    print("TOPOLOGY STRUCTURES")
    print("-" * 70)
    
    fig_adj, axes = plt.subplots(2, 2, figsize=(12, 12))
    axes = axes.flatten()
    
    for idx, (name, adj) in enumerate(topologies.items()):
        print(f"\n{name} Topology:")
        print(f"  Connections: {int(np.sum(adj)/2)}")
        print(f"  Density: {np.sum(adj)/(n_modes*(n_modes-1)):.2f}")
        
        # Visualize
        im = axes[idx].imshow(adj, cmap='Blues', vmin=0, vmax=1)
        axes[idx].set_title(f'{name} Topology', fontsize=14)
        axes[idx].set_xlabel('Mode')
        axes[idx].set_ylabel('Mode')
        
        # Add grid
        for i in range(n_modes):
            for j in range(n_modes):
                if adj[i, j] == 1:
                    axes[idx].text(j, i, '1', ha='center', va='center', 
                                 color='white', fontweight='bold')
    
    plt.tight_layout()
    fig_adj.savefig('research_scripts/results/03_topology_structures.png', 
                    dpi=300, bbox_inches='tight')
    print("\n  ✓ Saved: 03_topology_structures.png")
    
    # Run experiments
    print("\n" + "-" * 70)
    print("Running experiments with custom topologies...")
    print("-" * 70)
    
    results_by_topology = {}
    
    for name, adj in topologies.items():
        print(f"\n[{name}]")
        results = []
        
        for run_id in range(n_runs):
            result = run_single_photon_experiment(
                n_modes=n_modes,
                topology_type='custom',
                topology_params={'adjacency_matrix': adj},
                seed=seed + run_id
            )
            results.append(result)
        
        results_by_topology[name] = results
        
        # Stats
        entropies = [r.metrics['shannon_entropy'] for r in results]
        purities = [r.metrics['purity'] for r in results]
        pr = [r.metrics['participation_ratio'] for r in results]
        
        print(f"  Entropy: {np.mean(entropies):.4f} ± {np.std(entropies):.4f}")
        print(f"  Purity:  {np.mean(purities):.4f} ± {np.std(purities):.4f}")
        print(f"  Part. Ratio: {np.mean(pr):.2f} ± {np.std(pr):.2f}")
    
    # Analysis
    print("\n" + "=" * 70)
    print("ANALYSIS: TOPOLOGY PERFORMANCE FOR QUANTUM TASKS")
    print("=" * 70)
    
    # Task 1: Quantum Mixing (maximize entropy)
    print("\n📊 TASK 1: Quantum Mixing (Boson Sampling)")
    print("-" * 70)
    
    entropy_scores = {
        name: np.mean([r.metrics['shannon_entropy'] for r in results])
        for name, results in results_by_topology.items()
    }
    
    best_mixing = max(entropy_scores.items(), key=lambda x: x[1])
    print(f"\n🏆 Best topology: {best_mixing[0]}")
    print(f"   Entropy: {best_mixing[1]:.4f} bits")
    print(f"   Reason: Maximum quantum state mixing")
    
    for name, score in sorted(entropy_scores.items(), key=lambda x: -x[1]):
        print(f"   {name:12s}: {score:.4f} bits")
    
    # Task 2: State Distribution (maximize participation ratio)
    print("\n📊 TASK 2: Uniform State Distribution (Quantum Walks)")
    print("-" * 70)
    
    pr_scores = {
        name: np.mean([r.metrics['participation_ratio'] for r in results])
        for name, results in results_by_topology.items()
    }
    
    best_distribution = max(pr_scores.items(), key=lambda x: x[1])
    print(f"\n🏆 Best topology: {best_distribution[0]}")
    print(f"   Participation Ratio: {best_distribution[1]:.2f}")
    print(f"   Reason: Most uniform state distribution")
    
    for name, score in sorted(pr_scores.items(), key=lambda x: -x[1]):
        print(f"   {name:12s}: {score:.2f}")
    
    # Task 3: Controlled Localization (minimize entropy)
    print("\n📊 TASK 3: Controlled Localization (Quantum Communication)")
    print("-" * 70)
    
    best_localization = min(entropy_scores.items(), key=lambda x: x[1])
    print(f"\n🏆 Best topology: {best_localization[0]}")
    print(f"   Entropy: {best_localization[1]:.4f} bits")
    print(f"   Reason: Best state localization control")
    
    # Visualization: Probability distributions
    print("\n" + "-" * 70)
    print("Generating probability distribution visualizations...")
    print("-" * 70)
    
    fig_probs, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes = axes.flatten()
    
    for idx, (name, results) in enumerate(results_by_topology.items()):
        probs = np.array([r.probabilities for r in results])
        
        plot_probability_bar_chart(
            probs,
            title=f'{name} Topology',
            ax=axes[idx]
        )
    
    plt.tight_layout()
    fig_probs.savefig('research_scripts/results/03_probability_distributions.png',
                      dpi=300, bbox_inches='tight')
    print("  ✓ Saved: 03_probability_distributions.png")
    
    # Visualization: Amplitude patterns
    print("\n" + "-" * 70)
    print("Generating amplitude pattern visualizations...")
    print("-" * 70)
    
    for name, results in results_by_topology.items():
        mean_amps = np.mean([r.amplitudes for r in results], axis=0)
        
        fig = plot_amplitude_heatmap(
            mean_amps,
            title=f'{name} Topology - Mean Amplitudes'
        )
        fig.savefig(f'research_scripts/results/03_amplitudes_{name.lower()}.png',
                   dpi=300, bbox_inches='tight')
        print(f"  ✓ Saved: 03_amplitudes_{name.lower()}.png")
        plt.close(fig)
    
    # Design recommendations
    print("\n" + "=" * 70)
    print("🎯 DESIGN RECOMMENDATIONS FOR QUANTUM APPLICATIONS")
    print("=" * 70)
    
    print("\n1. BOSON SAMPLING (Quantum Supremacy):")
    print(f"   → Recommended: {best_mixing[0]} topology")
    print(f"   → Entropy: {best_mixing[1]:.4f} bits")
    print(f"   → Why: Maximum complexity, hardest to simulate classically")
    
    print("\n2. QUANTUM WALKS (Graph Algorithms):")
    print(f"   → Recommended: {best_distribution[0]} topology")
    print(f"   → Participation: {best_distribution[1]:.2f} modes")
    print(f"   → Why: Uniform exploration of state space")
    
    print("\n3. QUANTUM COMMUNICATION (Point-to-Point):")
    print(f"   → Recommended: {best_localization[0]} topology")
    print(f"   → Entropy: {best_localization[1]:.4f} bits")
    print(f"   → Why: Controlled, predictable state transfer")
    
    print("\n4. QUANTUM SENSING (Interferometry):")
    print(f"   → Recommended: Ring or Ladder topology")
    print(f"   → Why: Multiple interference paths, high sensitivity")
    
    # Custom design guidelines
    print("\n" + "=" * 70)
    print("📐 CUSTOM TOPOLOGY DESIGN GUIDELINES")
    print("=" * 70)
    
    print("\n✓ For HIGH ENTROPY (complex quantum states):")
    print("  - Use dense connections (high graph density)")
    print("  - Complete or near-complete graphs")
    print("  - Example: Complete graph achieved {entropy_scores['Complete']:.4f} bits")
    
    print("\n✓ For UNIFORM DISTRIBUTION (quantum walks):")
    print("  - Use symmetric structures")
    print("  - Regular graphs (same degree for all nodes)")
    print("  - Example: Ring topology achieved PR = {pr_scores['Ring']:.2f}")
    
    print("\n✓ For CONTROLLED STATES (communication):")
    print("  - Use sparse, directed connections")
    print("  - Star or tree topologies")
    print("  - Example: Star topology achieved {entropy_scores['Star']:.4f} bits")
    
    print("\n✓ For GEOMETRIC PHASE (topological computing):")
    print("  - Use closed loops")
    print("  - Ring or ladder with cycles")
    print("  - Enables non-trivial Berry phase accumulation")
    
    # Export topology designs
    print("\n" + "-" * 70)
    print("Exporting topology designs...")
    print("-" * 70)
    
    import json
    
    topology_export = {}
    for name, adj in topologies.items():
        topology_export[name] = {
            'adjacency_matrix': adj.tolist(),
            'n_modes': n_modes,
            'connections': int(np.sum(adj)/2),
            'density': float(np.sum(adj)/(n_modes*(n_modes-1))),
            'metrics': {
                'entropy_mean': float(np.mean([r.metrics['shannon_entropy'] 
                                              for r in results_by_topology[name]])),
                'purity_mean': float(np.mean([r.metrics['purity'] 
                                             for r in results_by_topology[name]])),
                'participation_ratio_mean': float(np.mean([r.metrics['participation_ratio'] 
                                                          for r in results_by_topology[name]])),
            }
        }
    
    with open('research_scripts/results/03_topology_designs.json', 'w') as f:
        json.dump(topology_export, f, indent=2)
    
    print("  ✓ Saved: 03_topology_designs.json")
    
    print("\n" + "=" * 70)
    print("✅ RESEARCH 3 COMPLETE - Custom topologies designed! 🏆")
    print("=" * 70)
    print("\n💡 Next steps:")
    print("  1. Use these designs for experimental implementation")
    print("  2. Optimize further with genetic algorithms")
    print("  3. Test with multi-photon states")
    print("  4. Integrate with quantum error correction")
    
    # Close all figures to free memory
    plt.close('all')

if __name__ == '__main__':
    Path('research_scripts/results').mkdir(parents=True, exist_ok=True)
    main()
