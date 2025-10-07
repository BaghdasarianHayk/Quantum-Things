"""
Optimal topologies discovered through genetic algorithm optimization.

These topologies were found using evolutionary algorithms and demonstrate
superior performance compared to hand-designed topologies.
"""

import numpy as np
from typing import Dict, Any


def get_optimal_topology(name: str = 'ga_optimal_v1') -> Dict[str, Any]:
    """
    Get optimal topology configuration.
    
    Args:
        name: Name of optimal topology
            - 'ga_optimal_v1': Best topology from genetic algorithm (entropy=2.5488)
    
    Returns:
        Dictionary with topology configuration
    
    Raises:
        ValueError: If topology name is unknown
    """
    topologies = {
        'ga_optimal_v1': {
            'name': 'GA Optimal v1',
            'description': 'Optimal topology found by genetic algorithm',
            'metric': 'entropy',
            'score': 2.5488,
            'improvement_vs_ring': 0.11,  # 11% better than Ring
            'n_modes': 6,
            'connections': 6,
            'adjacency_matrix': np.array([
                [0, 1, 1, 0, 1, 0],
                [1, 0, 0, 0, 1, 1],
                [1, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 1, 0],
                [1, 1, 0, 1, 0, 0],
                [0, 1, 0, 0, 0, 0]
            ], dtype=float),
            'algorithm': 'genetic',
            'population_size': 30,
            'n_generations': 15,
            'discovered': '2025-10-06'
        }
    }
    
    if name not in topologies:
        available = ', '.join(topologies.keys())
        raise ValueError(f"Unknown topology '{name}'. Available: {available}")
    
    return topologies[name]


def list_optimal_topologies() -> list:
    """
    List all available optimal topologies.
    
    Returns:
        List of topology names
    """
    return ['ga_optimal_v1']


def compare_with_standard_topologies() -> Dict[str, float]:
    """
    Compare optimal topologies with standard hand-designed ones.
    
    Returns:
        Dictionary mapping topology names to entropy scores
    """
    return {
        'Star': 1.938,
        'Ladder': 1.992,
        'Complete': 2.160,
        'Ring': 2.296,
        'GA Optimal v1': 2.5488  # 🏆 BEST!
    }


def get_topology_insights(name: str = 'ga_optimal_v1') -> str:
    """
    Get insights about optimal topology structure.
    
    Args:
        name: Topology name
    
    Returns:
        Human-readable insights
    """
    topology = get_optimal_topology(name)
    adj = topology['adjacency_matrix']
    
    insights = f"""
🏆 {topology['name']} Topology Insights

📊 Performance:
  • Entropy: {topology['score']:.4f} bits
  • Improvement: +{topology['improvement_vs_ring']*100:.0f}% vs Ring
  • Quantum advantage: {2**topology['score']:.1f}x harder to simulate

🔗 Structure:
  • Modes: {topology['n_modes']}
  • Connections: {topology['connections']}
  • Type: Asymmetric hub topology
  
🧬 Discovery:
  • Algorithm: {topology['algorithm'].capitalize()}
  • Population: {topology['population_size']} topologies
  • Generations: {topology['n_generations']}
  • Date: {topology['discovered']}

💡 Key Features:
"""
    
    # Analyze connection pattern
    for i in range(topology['n_modes']):
        connected = [j for j in range(topology['n_modes']) if adj[i, j] == 1]
        if len(connected) > 0:
            insights += f"  • Mode {i} → {connected} ({len(connected)} connections)\n"
    
    insights += f"""
🚀 Use Cases:
  • Boson Sampling experiments
  • Quantum supremacy demonstrations
  • High-entropy quantum state generation
  • Photonic quantum computing
"""
    
    return insights


# Example usage
if __name__ == '__main__':
    print("=" * 70)
    print("OPTIMAL TOPOLOGIES")
    print("=" * 70)
    
    # List available
    print("\n📋 Available optimal topologies:")
    for name in list_optimal_topologies():
        topo = get_optimal_topology(name)
        print(f"  • {name}: {topo['description']} (entropy={topo['score']:.4f})")
    
    # Show insights
    print("\n" + get_topology_insights())
    
    # Comparison
    print("\n📊 Comparison with standard topologies:")
    comparison = compare_with_standard_topologies()
    for name, score in sorted(comparison.items(), key=lambda x: x[1], reverse=True):
        marker = "🏆" if score == max(comparison.values()) else "  "
        print(f"{marker} {name:<20} {score:.4f} bits")
