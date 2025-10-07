"""
Visualization utilities for photonic experiments.

Provides functions to create publication-quality plots:
- Probability bar charts
- Amplitude heatmaps
- Noise sweep plots
- Topology comparison plots
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import List, Dict, Optional, Tuple
import pandas as pd

# Configure matplotlib style for publication-quality plots
plt.style.use('seaborn-v0_8-paper' if 'seaborn-v0_8-paper' in plt.style.available else 'default')
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['font.size'] = 12
plt.rcParams['axes.labelsize'] = 14
plt.rcParams['axes.titlesize'] = 16
plt.rcParams['legend.fontsize'] = 12


def plot_probability_bar_chart(probabilities: np.ndarray,
                               labels: Optional[List[str]] = None,
                               title: str = 'Output Probability Distribution',
                               save_path: Optional[str] = None,
                               ax: Optional[plt.Axes] = None) -> plt.Figure:
    """
    Plot bar chart of output probabilities.
    
    Args:
        probabilities: Probability distribution (1D or 2D array)
            - 1D: Single distribution
            - 2D: Multiple distributions (rows are different runs)
        labels: Labels for each mode (optional)
        title: Plot title
        save_path: Path to save figure (optional)
        ax: Matplotlib axes to plot on (optional)
    
    Returns:
        Matplotlib figure
    
    Examples:
        >>> probs = np.array([0.4, 0.3, 0.2, 0.1])
        >>> fig = plot_probability_bar_chart(probs)
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 6))
    else:
        fig = ax.figure
    
    # Handle 2D array (multiple runs)
    if probabilities.ndim == 2:
        mean_probs = np.mean(probabilities, axis=0)
        std_probs = np.std(probabilities, axis=0)
        has_error = True
    else:
        mean_probs = probabilities
        std_probs = None
        has_error = False
    
    n_modes = len(mean_probs)
    x = np.arange(n_modes)
    
    # Create labels if not provided
    if labels is None:
        labels = [f'Mode {i}' for i in range(n_modes)]
    
    # Plot bars
    if has_error:
        ax.bar(x, mean_probs, yerr=std_probs, capsize=5, alpha=0.7,
               color='steelblue', edgecolor='black', linewidth=1.5)
    else:
        ax.bar(x, mean_probs, alpha=0.7, color='steelblue',
               edgecolor='black', linewidth=1.5)
    
    ax.set_xlabel('Output Mode')
    ax.set_ylabel('Probability')
    ax.set_title(title)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=45 if n_modes > 8 else 0)
    ax.grid(axis='y', alpha=0.3)
    ax.set_ylim(0, max(mean_probs) * 1.2)
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved plot to {save_path}")
    
    return fig


def plot_amplitude_heatmap(amplitudes: np.ndarray,
                           title: str = 'Output Amplitudes',
                           save_path: Optional[str] = None) -> plt.Figure:
    """
    Plot heatmap of amplitude real and imaginary parts.
    
    Args:
        amplitudes: Complex amplitude array (1D or 2D)
        title: Plot title
        save_path: Path to save figure (optional)
    
    Returns:
        Matplotlib figure
    
    Examples:
        >>> amps = np.array([1+0j, 0.5+0.5j, 0+1j, -0.5+0.5j])
        >>> fig = plot_amplitude_heatmap(amps)
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Handle 2D array
    if amplitudes.ndim == 2:
        mean_amps = np.mean(amplitudes, axis=0)
    else:
        mean_amps = amplitudes
    
    n_modes = len(mean_amps)
    
    # Real part
    real_parts = mean_amps.real.reshape(1, -1)
    im1 = ax1.imshow(real_parts, cmap='RdBu_r', aspect='auto', vmin=-1, vmax=1)
    ax1.set_title('Real Part')
    ax1.set_xlabel('Mode')
    ax1.set_yticks([])
    ax1.set_xticks(range(n_modes))
    plt.colorbar(im1, ax=ax1, label='Amplitude')
    
    # Imaginary part
    imag_parts = mean_amps.imag.reshape(1, -1)
    im2 = ax2.imshow(imag_parts, cmap='RdBu_r', aspect='auto', vmin=-1, vmax=1)
    ax2.set_title('Imaginary Part')
    ax2.set_xlabel('Mode')
    ax2.set_yticks([])
    ax2.set_xticks(range(n_modes))
    plt.colorbar(im2, ax=ax2, label='Amplitude')
    
    fig.suptitle(title, fontsize=16, y=1.02)
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved plot to {save_path}")
    
    return fig


def plot_noise_sweep(noise_levels: np.ndarray,
                    metric_values: Dict[str, np.ndarray],
                    xlabel: str = 'Noise Level (rad)',
                    title: str = 'Metrics vs Noise Level',
                    save_path: Optional[str] = None) -> plt.Figure:
    """
    Plot metrics as a function of noise level.
    
    Args:
        noise_levels: Array of noise levels
        metric_values: Dict mapping metric names to arrays of values
        xlabel: X-axis label
        title: Plot title
        save_path: Path to save figure (optional)
    
    Returns:
        Matplotlib figure
    
    Examples:
        >>> noise = np.linspace(0, 0.5, 10)
        >>> metrics = {'entropy': np.random.rand(10), 'kl_div': np.random.rand(10)}
        >>> fig = plot_noise_sweep(noise, metrics)
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = plt.cm.tab10(np.linspace(0, 1, len(metric_values)))
    
    for (metric_name, values), color in zip(metric_values.items(), colors):
        # Handle 2D arrays (multiple runs per noise level)
        if values.ndim == 2:
            mean_vals = np.mean(values, axis=1)
            std_vals = np.std(values, axis=1)
            ax.errorbar(noise_levels, mean_vals, yerr=std_vals,
                       label=metric_name, marker='o', capsize=5,
                       color=color, linewidth=2, markersize=6)
        else:
            ax.plot(noise_levels, values, label=metric_name,
                   marker='o', color=color, linewidth=2, markersize=6)
    
    ax.set_xlabel(xlabel)
    ax.set_ylabel('Metric Value')
    ax.set_title(title)
    ax.legend()
    ax.grid(alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved plot to {save_path}")
    
    return fig


def plot_topology_comparison(topology_names: List[str],
                            metric_values: Dict[str, np.ndarray],
                            title: str = 'Topology Comparison',
                            save_path: Optional[str] = None) -> plt.Figure:
    """
    Plot comparison of metrics across different topologies.
    
    Args:
        topology_names: List of topology names
        metric_values: Dict mapping metric names to arrays of values
            Each array has shape (n_topologies,) or (n_topologies, n_runs)
        title: Plot title
        save_path: Path to save figure (optional)
    
    Returns:
        Matplotlib figure
    
    Examples:
        >>> topologies = ['linear', 'loop', 'cross', 'random']
        >>> metrics = {'entropy': np.random.rand(4, 10)}
        >>> fig = plot_topology_comparison(topologies, metrics)
    """
    n_topologies = len(topology_names)
    n_metrics = len(metric_values)
    
    fig, axes = plt.subplots(1, n_metrics, figsize=(6 * n_metrics, 5))
    
    if n_metrics == 1:
        axes = [axes]
    
    x = np.arange(n_topologies)
    width = 0.6
    
    for ax, (metric_name, values) in zip(axes, metric_values.items()):
        # Handle 2D arrays (multiple runs per topology)
        if values.ndim == 2:
            mean_vals = np.mean(values, axis=1)
            std_vals = np.std(values, axis=1)
            ax.bar(x, mean_vals, width, yerr=std_vals, capsize=5,
                  alpha=0.7, color='steelblue', edgecolor='black', linewidth=1.5)
        else:
            ax.bar(x, values, width, alpha=0.7, color='steelblue',
                  edgecolor='black', linewidth=1.5)
        
        ax.set_xlabel('Topology')
        ax.set_ylabel(metric_name.replace('_', ' ').title())
        ax.set_title(metric_name.replace('_', ' ').title())
        ax.set_xticks(x)
        ax.set_xticklabels(topology_names, rotation=45)
        ax.grid(axis='y', alpha=0.3)
    
    fig.suptitle(title, fontsize=16, y=1.02)
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved plot to {save_path}")
    
    return fig


def plot_probability_evolution(probabilities_list: List[np.ndarray],
                               labels: List[str],
                               title: str = 'Probability Evolution',
                               save_path: Optional[str] = None) -> plt.Figure:
    """
    Plot evolution of probability distribution across different conditions.
    
    Args:
        probabilities_list: List of probability distributions
        labels: Labels for each distribution
        title: Plot title
        save_path: Path to save figure (optional)
    
    Returns:
        Matplotlib figure
    """
    fig, ax = plt.subplots(figsize=(12, 6))
    
    n_modes = len(probabilities_list[0])
    x = np.arange(n_modes)
    width = 0.8 / len(probabilities_list)
    
    colors = plt.cm.tab10(np.linspace(0, 1, len(probabilities_list)))
    
    for i, (probs, label, color) in enumerate(zip(probabilities_list, labels, colors)):
        offset = (i - len(probabilities_list) / 2) * width + width / 2
        ax.bar(x + offset, probs, width, label=label, alpha=0.7,
              color=color, edgecolor='black', linewidth=1)
    
    ax.set_xlabel('Output Mode')
    ax.set_ylabel('Probability')
    ax.set_title(title)
    ax.set_xticks(x)
    ax.set_xticklabels([f'Mode {i}' for i in range(n_modes)])
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved plot to {save_path}")
    
    return fig


def create_summary_figure(results_list: List,
                         topology_names: List[str],
                         save_path: Optional[str] = None) -> plt.Figure:
    """
    Create a comprehensive summary figure with multiple subplots.
    
    Args:
        results_list: List of ExperimentResult lists (one per topology)
        topology_names: Names of topologies
        save_path: Path to save figure (optional)
    
    Returns:
        Matplotlib figure
    """
    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.3)
    
    # Extract data
    all_probs = []
    all_entropies = []
    
    for results in results_list:
        probs = np.array([r.probabilities for r in results])
        entropies = np.array([r.metrics['shannon_entropy'] for r in results])
        all_probs.append(np.mean(probs, axis=0))
        all_entropies.append(entropies)
    
    # Plot 1: Probability distributions
    ax1 = fig.add_subplot(gs[0, 0])
    plot_probability_evolution(all_probs, topology_names,
                               title='Mean Probability Distributions',
                               save_path=None)
    
    # Plot 2: Entropy comparison
    ax2 = fig.add_subplot(gs[0, 1])
    entropy_data = {'Shannon Entropy': np.array(all_entropies).T}
    plot_topology_comparison(topology_names, entropy_data,
                            title='Entropy Comparison',
                            save_path=None)
    
    # Plot 3: First topology detailed
    ax3 = fig.add_subplot(gs[1, 0])
    probs_2d = np.array([r.probabilities for r in results_list[0]])
    plot_probability_bar_chart(probs_2d, title=f'{topology_names[0]} Topology',
                               save_path=None, ax=ax3)
    
    # Plot 4: Amplitude heatmap for first topology
    ax4 = fig.add_subplot(gs[1, 1])
    amps = np.array([r.amplitudes for r in results_list[0]])
    # Use the existing function but we'll need to adjust
    
    fig.suptitle('Photonic Topology Experiment Summary', fontsize=18, y=0.98)
    
    if save_path:
        fig.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved summary figure to {save_path}")
    
    return fig
