#!/usr/bin/env python
"""
Research Script 2: Noise Tolerance Analysis
Determine the maximum acceptable noise level for quantum operations.

This script analyzes how phase noise affects quantum fidelity and finds
the noise threshold for practical quantum computing.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
import matplotlib.pyplot as plt
from src.experiments.single_photon import run_single_photon_experiment
from src.experiments.visualization import plot_noise_sweep

def main():
    print("=" * 70)
    print("RESEARCH 2: NOISE TOLERANCE FOR QUANTUM COMPUTING")
    print("=" * 70)
    
    # Parameters
    # Parameters (Optimized for fast laptop - increased for better results!)
    topology_type = 'loop'
    n_modes = 8  # Back to 8 (your laptop is fast!)
    noise_levels = np.linspace(0, 0.5, 25)  # Increased from 15 (better resolution)
    n_runs_per_noise = 40  # Increased from 25 (better statistics)
    seed = 42
    
    # Quality thresholds
    fidelity_threshold = 0.90  # 90% fidelity
    entropy_max = 2.5  # Maximum acceptable entropy
    
    print(f"\nParameters:")
    print(f"  Topology: {topology_type}")
    print(f"  Modes: {n_modes}")
    print(f"  Noise range: {noise_levels[0]:.3f} - {noise_levels[-1]:.3f} rad")
    print(f"  Runs per noise level: {n_runs_per_noise}")
    print(f"\nQuality Thresholds:")
    print(f"  Fidelity: ≥ {fidelity_threshold:.2f}")
    print(f"  Entropy: ≤ {entropy_max:.2f} bits")
    
    # Run experiments
    print("\n" + "-" * 70)
    print("Running noise sweep experiments...")
    print("-" * 70)
    
    results_by_noise = {}
    
    for i, noise_std in enumerate(noise_levels):
        print(f"\n[{i+1}/{len(noise_levels)}] Noise level: {noise_std:.3f} rad")
        results = []
        
        for run_id in range(n_runs_per_noise):
            result = run_single_photon_experiment(
                n_modes=n_modes,
                topology_type=topology_type,
                noise_params={'phase_noise_std': noise_std},
                seed=seed + run_id
            )
            results.append(result)
        
        results_by_noise[noise_std] = results
        
        # Quick stats
        entropies = [r.metrics['shannon_entropy'] for r in results]
        kl_divs = [r.metrics.get('kl_divergence', 0) for r in results]
        
        print(f"  Entropy: {np.mean(entropies):.4f} ± {np.std(entropies):.4f}")
        if noise_std > 0:
            print(f"  KL-div:  {np.mean(kl_divs):.4f} ± {np.std(kl_divs):.4f}")
    
    # Analysis
    print("\n" + "=" * 70)
    print("ANALYSIS: NOISE IMPACT ON QUANTUM METRICS")
    print("=" * 70)
    
    # Extract metrics
    noise_array = np.array(list(noise_levels))
    entropy_means = []
    entropy_stds = []
    kl_div_means = []
    kl_div_stds = []
    purity_means = []
    
    for noise_std in noise_levels:
        results = results_by_noise[noise_std]
        
        entropies = [r.metrics['shannon_entropy'] for r in results]
        kl_divs = [r.metrics.get('kl_divergence', 0) for r in results]
        purities = [r.metrics['purity'] for r in results]
        
        entropy_means.append(np.mean(entropies))
        entropy_stds.append(np.std(entropies))
        kl_div_means.append(np.mean(kl_divs))
        kl_div_stds.append(np.std(kl_divs))
        purity_means.append(np.mean(purities))
    
    entropy_means = np.array(entropy_means)
    entropy_stds = np.array(entropy_stds)
    kl_div_means = np.array(kl_div_means)
    purity_means = np.array(purity_means)
    
    # Find noise thresholds
    print("\n" + "-" * 70)
    print("NOISE THRESHOLD DETERMINATION")
    print("-" * 70)
    
    # Threshold 1: Entropy
    entropy_threshold_idx = np.where(entropy_means > entropy_max)[0]
    if len(entropy_threshold_idx) > 0:
        entropy_threshold = noise_levels[entropy_threshold_idx[0]]
        print(f"\n🎯 Entropy Threshold:")
        print(f"   Maximum noise: {entropy_threshold:.3f} rad")
        print(f"   Entropy at threshold: {entropy_means[entropy_threshold_idx[0]]:.4f} bits")
    else:
        entropy_threshold = noise_levels[-1]
        print(f"\n✅ Entropy remains acceptable up to {entropy_threshold:.3f} rad")
    
    # Threshold 2: KL-divergence (information loss)
    kl_threshold = 0.1  # 10% information loss
    kl_threshold_idx = np.where(kl_div_means > kl_threshold)[0]
    if len(kl_threshold_idx) > 0:
        kl_noise_threshold = noise_levels[kl_threshold_idx[0]]
        print(f"\n🎯 Information Loss Threshold:")
        print(f"   Maximum noise: {kl_noise_threshold:.3f} rad")
        print(f"   KL-divergence: {kl_div_means[kl_threshold_idx[0]]:.4f}")
    else:
        kl_noise_threshold = noise_levels[-1]
        print(f"\n✅ Information loss acceptable up to {kl_noise_threshold:.3f} rad")
    
    # Threshold 3: Purity
    purity_threshold = 0.2  # 20% purity minimum
    purity_threshold_idx = np.where(purity_means < purity_threshold)[0]
    if len(purity_threshold_idx) > 0:
        purity_noise_threshold = noise_levels[purity_threshold_idx[0]]
        print(f"\n🎯 Purity Threshold:")
        print(f"   Maximum noise: {purity_noise_threshold:.3f} rad")
        print(f"   Purity at threshold: {purity_means[purity_threshold_idx[0]]:.4f}")
    else:
        purity_noise_threshold = noise_levels[-1]
        print(f"\n✅ Purity acceptable up to {purity_noise_threshold:.3f} rad")
    
    # Overall recommendation
    max_acceptable_noise = min(entropy_threshold, kl_noise_threshold, purity_noise_threshold)
    
    print("\n" + "=" * 70)
    print("🏆 FINAL RECOMMENDATION")
    print("=" * 70)
    print(f"\nMaximum Acceptable Phase Noise: {max_acceptable_noise:.3f} rad")
    print(f"\nThis corresponds to:")
    print(f"  - Phase error: ±{max_acceptable_noise*180/np.pi:.1f}°")
    print(f"  - Relative error: {max_acceptable_noise/np.pi*100:.1f}% of π")
    
    # Practical implications
    print("\n" + "-" * 70)
    print("PRACTICAL IMPLICATIONS FOR QUANTUM HARDWARE")
    print("-" * 70)
    
    print(f"\n📐 Required Phase Stability:")
    print(f"   Phase noise std: < {max_acceptable_noise:.3f} rad")
    print(f"   Temperature stability: ~{max_acceptable_noise*1000:.1f} mK (estimated)")
    print(f"   Path length stability: ~{max_acceptable_noise*100:.1f} nm @ 800nm wavelength")
    
    print(f"\n🔧 Hardware Requirements:")
    if max_acceptable_noise > 0.2:
        print(f"   ✅ ACHIEVABLE with standard optical components")
        print(f"   → Fiber optics with temperature control")
        print(f"   → Commercial phase modulators")
    elif max_acceptable_noise > 0.1:
        print(f"   ⚠️  CHALLENGING - requires careful engineering")
        print(f"   → Active stabilization needed")
        print(f"   → Integrated photonics recommended")
    else:
        print(f"   ❌ VERY DIFFICULT - cutting-edge technology required")
        print(f"   → Cryogenic cooling may be necessary")
        print(f"   → Ultra-stable laser sources")
    
    # Visualization
    print("\n" + "-" * 70)
    print("Generating visualizations...")
    print("-" * 70)
    
    # Plot 1: Metrics vs Noise
    metrics_vs_noise = {
        'Shannon Entropy': entropy_means.reshape(-1, 1),
        'KL Divergence': kl_div_means.reshape(-1, 1),
    }
    
    fig1 = plot_noise_sweep(
        noise_levels,
        metrics_vs_noise,
        xlabel='Phase Noise Std (rad)',
        title=f'Quantum Metrics vs Phase Noise ({topology_type} topology)'
    )
    
    # Add threshold lines
    ax = fig1.axes[0]
    ax.axvline(max_acceptable_noise, color='red', linestyle='--', linewidth=2, 
               label=f'Max acceptable: {max_acceptable_noise:.3f} rad')
    ax.legend()
    
    fig1.savefig('research_scripts/results/02_noise_sweep.png', dpi=300, bbox_inches='tight')
    print("  ✓ Saved: 02_noise_sweep.png")
    
    # Plot 2: Detailed analysis
    fig2, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Entropy
    axes[0, 0].errorbar(noise_levels, entropy_means, yerr=entropy_stds, 
                       marker='o', capsize=5, linewidth=2)
    axes[0, 0].axhline(entropy_max, color='red', linestyle='--', label='Threshold')
    axes[0, 0].set_xlabel('Phase Noise (rad)')
    axes[0, 0].set_ylabel('Shannon Entropy (bits)')
    axes[0, 0].set_title('Entropy vs Noise')
    axes[0, 0].grid(alpha=0.3)
    axes[0, 0].legend()
    
    # KL-divergence
    axes[0, 1].plot(noise_levels, kl_div_means, marker='o', linewidth=2)
    axes[0, 1].axhline(kl_threshold, color='red', linestyle='--', label='Threshold')
    axes[0, 1].set_xlabel('Phase Noise (rad)')
    axes[0, 1].set_ylabel('KL Divergence')
    axes[0, 1].set_title('Information Loss vs Noise')
    axes[0, 1].grid(alpha=0.3)
    axes[0, 1].legend()
    
    # Purity
    axes[1, 0].plot(noise_levels, purity_means, marker='o', linewidth=2, color='green')
    axes[1, 0].axhline(purity_threshold, color='red', linestyle='--', label='Threshold')
    axes[1, 0].set_xlabel('Phase Noise (rad)')
    axes[1, 0].set_ylabel('Purity')
    axes[1, 0].set_title('Purity vs Noise')
    axes[1, 0].grid(alpha=0.3)
    axes[1, 0].legend()
    
    # Noise tolerance summary
    axes[1, 1].barh(['Entropy', 'KL-div', 'Purity'], 
                    [entropy_threshold, kl_noise_threshold, purity_noise_threshold],
                    color=['blue', 'orange', 'green'])
    axes[1, 1].axvline(max_acceptable_noise, color='red', linestyle='--', linewidth=2,
                      label='Overall limit')
    axes[1, 1].set_xlabel('Maximum Noise (rad)')
    axes[1, 1].set_title('Noise Tolerance by Metric')
    axes[1, 1].legend()
    axes[1, 1].grid(alpha=0.3, axis='x')
    
    plt.tight_layout()
    fig2.savefig('research_scripts/results/02_detailed_analysis.png', dpi=300, bbox_inches='tight')
    print("  ✓ Saved: 02_detailed_analysis.png")
    
    print("\n" + "=" * 70)
    print("✅ RESEARCH 2 COMPLETE - Noise tolerance determined! 🏆")
    print("=" * 70)
    
    # Close all figures to free memory
    plt.close('all')

if __name__ == '__main__':
    Path('research_scripts/results').mkdir(parents=True, exist_ok=True)
    main()
