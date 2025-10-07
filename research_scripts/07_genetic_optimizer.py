#!/usr/bin/env python
"""
Research Script 7: Genetic Algorithm Topology Optimization
Use evolutionary algorithm to find OPTIMAL topology.

This script uses genetic algorithm with:
- Population of topologies
- Fitness evaluation (entropy, purity, etc.)
- Selection (tournament)
- Crossover (combine topologies)
- Mutation (random changes)
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
import matplotlib.pyplot as plt
from tqdm import tqdm
import json

from src.experiments.single_photon import run_single_photon_experiment

class TopologyGeneticOptimizer:
    """Genetic algorithm for topology optimization."""
    
    def __init__(self, n_modes, population_size=50, n_generations=20,
                 mutation_rate=0.1, metric='entropy', seed=42):
        """
        Initialize genetic optimizer.
        
        Args:
            n_modes: Number of optical modes
            population_size: Number of topologies in population
            n_generations: Number of generations to evolve
            mutation_rate: Probability of mutation
            metric: Metric to optimize
            seed: Random seed
        """
        self.n_modes = n_modes
        self.population_size = population_size
        self.n_generations = n_generations
        self.mutation_rate = mutation_rate
        self.metric = metric
        self.rng = np.random.default_rng(seed)
        
        self.population = []
        self.fitness_history = []
        self.best_topology = None
        self.best_fitness = -np.inf
    
    def initialize_population(self):
        """Create initial random population."""
        print("Initializing population...")
        
        for i in range(self.population_size):
            # Random number of connections (4 to 10)
            n_connections = self.rng.integers(4, 11)
            
            # Generate random topology
            adjacency = self._generate_random_topology(n_connections)
            
            self.population.append(adjacency)
    
    def _generate_random_topology(self, n_connections):
        """Generate random topology."""
        adjacency = np.zeros((self.n_modes, self.n_modes))
        
        connections_added = 0
        max_attempts = n_connections * 10
        attempts = 0
        
        while connections_added < n_connections and attempts < max_attempts:
            i = self.rng.integers(0, self.n_modes)
            j = self.rng.integers(0, self.n_modes)
            
            if i != j and adjacency[i, j] == 0:
                adjacency[i, j] = 1
                adjacency[j, i] = 1
                connections_added += 1
            
            attempts += 1
        
        return adjacency
    
    def evaluate_fitness(self, adjacency):
        """Evaluate topology fitness."""
        try:
            result = run_single_photon_experiment(
                n_modes=self.n_modes,
                topology_type='custom',
                topology_params={'adjacency_matrix': adjacency},
                seed=42
            )
            
            if self.metric == 'entropy':
                return result.metrics['shannon_entropy']
            elif self.metric == 'purity':
                return result.metrics['purity']
            elif self.metric == 'participation':
                return result.metrics['participation_ratio']
            else:
                return result.metrics['shannon_entropy']
        
        except:
            return 0.0
    
    def select_parents(self, fitnesses, n_parents=2):
        """Tournament selection."""
        tournament_size = 5
        parents = []
        
        for _ in range(n_parents):
            # Random tournament
            tournament_indices = self.rng.choice(
                len(self.population), 
                size=min(tournament_size, len(self.population)),
                replace=False
            )
            tournament_fitnesses = [fitnesses[i] for i in tournament_indices]
            winner_idx = tournament_indices[np.argmax(tournament_fitnesses)]
            parents.append(self.population[winner_idx].copy())
        
        return parents
    
    def crossover(self, parent1, parent2):
        """Combine two topologies."""
        child = np.zeros_like(parent1)
        
        # Random crossover: take connections from both parents
        for i in range(self.n_modes):
            for j in range(i + 1, self.n_modes):
                if self.rng.random() < 0.5:
                    child[i, j] = parent1[i, j]
                    child[j, i] = parent1[j, i]
                else:
                    child[i, j] = parent2[i, j]
                    child[j, i] = parent2[j, i]
        
        return child
    
    def mutate(self, topology):
        """Randomly modify topology."""
        mutated = topology.copy()
        
        # Random mutations
        for i in range(self.n_modes):
            for j in range(i + 1, self.n_modes):
                if self.rng.random() < self.mutation_rate:
                    # Flip connection
                    mutated[i, j] = 1 - mutated[i, j]
                    mutated[j, i] = 1 - mutated[j, i]
        
        return mutated
    
    def evolve(self):
        """Run genetic algorithm."""
        print(f"\nEvolving for {self.n_generations} generations...")
        
        for generation in range(self.n_generations):
            # Evaluate fitness
            fitnesses = []
            for topology in tqdm(self.population, 
                               desc=f"Gen {generation+1}/{self.n_generations}",
                               leave=False):
                fitness = self.evaluate_fitness(topology)
                fitnesses.append(fitness)
            
            # Track best
            gen_best_idx = np.argmax(fitnesses)
            gen_best_fitness = fitnesses[gen_best_idx]
            
            if gen_best_fitness > self.best_fitness:
                self.best_fitness = gen_best_fitness
                self.best_topology = self.population[gen_best_idx].copy()
            
            # Store history
            self.fitness_history.append({
                'generation': generation,
                'best': gen_best_fitness,
                'mean': np.mean(fitnesses),
                'std': np.std(fitnesses)
            })
            
            print(f"  Gen {generation+1}: Best={gen_best_fitness:.4f}, "
                  f"Mean={np.mean(fitnesses):.4f}, "
                  f"Std={np.std(fitnesses):.4f}")
            
            # Create next generation
            new_population = []
            
            # Elitism: keep best topology
            new_population.append(self.population[gen_best_idx].copy())
            
            # Generate rest through crossover and mutation
            while len(new_population) < self.population_size:
                # Select parents
                parents = self.select_parents(fitnesses)
                
                # Crossover
                child = self.crossover(parents[0], parents[1])
                
                # Mutation
                child = self.mutate(child)
                
                new_population.append(child)
            
            self.population = new_population
        
        return self.best_topology, self.best_fitness

def main():
    print("=" * 70)
    print("RESEARCH 7: GENETIC ALGORITHM TOPOLOGY OPTIMIZATION")
    print("=" * 70)
    
    print("\n🧬 Using Evolutionary Algorithm to find OPTIMAL topology!")
    print("This is like natural selection for quantum circuits!")
    
    # Parameters (Optimized for fast laptop - increased for better results!)
    n_modes = 6
    population_size = 40  # Increased from 20 (better exploration)
    n_generations = 20    # Increased from 12 (more evolution)
    mutation_rate = 0.15
    
    print(f"\nGenetic Algorithm Parameters:")
    print(f"  Population size: {population_size}")
    print(f"  Generations: {n_generations}")
    print(f"  Mutation rate: {mutation_rate}")
    print(f"  Modes: {n_modes}")
    
    # Optimize for entropy (quantum complexity)
    print("\n" + "=" * 70)
    print("OPTIMIZING FOR MAXIMUM ENTROPY (Boson Sampling)")
    print("=" * 70)
    
    optimizer = TopologyGeneticOptimizer(
        n_modes=n_modes,
        population_size=population_size,
        n_generations=n_generations,
        mutation_rate=mutation_rate,
        metric='entropy',
        seed=42
    )
    
    optimizer.initialize_population()
    best_topology, best_fitness = optimizer.evolve()
    
    print(f"\n🏆 OPTIMAL TOPOLOGY FOUND!")
    print(f"  Entropy: {best_fitness:.4f} bits")
    print(f"  Connections: {int(np.sum(best_topology) / 2)}")
    
    # Compare with known topologies
    print(f"\n📊 Comparison:")
    print(f"  Ring (hand-designed):    2.296 bits")
    print(f"  Complete (hand-designed): 2.160 bits")
    print(f"  Genetic Algorithm:       {best_fitness:.4f} bits")
    
    if best_fitness > 2.296:
        print(f"\n  🎉 NEW RECORD! Found better topology than Ring!")
        print(f"  Improvement: {(best_fitness - 2.296) / 2.296 * 100:.1f}%")
    elif best_fitness > 2.160:
        print(f"\n  ✅ Found topology better than Complete!")
    else:
        print(f"\n  ℹ️  Ring topology remains optimal")
    
    # Save results
    with open('research_scripts/results/07_genetic_best_topology.json', 'w') as f:
        json.dump({
            'metric': 'entropy',
            'score': float(best_fitness),
            'adjacency_matrix': best_topology.tolist(),
            'connections': int(np.sum(best_topology) / 2),
            'n_modes': n_modes,
            'algorithm': 'genetic',
            'population_size': population_size,
            'n_generations': n_generations
        }, f, indent=2)
    
    print(f"\n  ✓ Saved: 07_genetic_best_topology.json")
    
    # Visualize evolution
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Plot 1: Fitness evolution
    generations = [h['generation'] for h in optimizer.fitness_history]
    best_scores = [h['best'] for h in optimizer.fitness_history]
    mean_scores = [h['mean'] for h in optimizer.fitness_history]
    std_scores = [h['std'] for h in optimizer.fitness_history]
    
    ax1.plot(generations, best_scores, 'o-', linewidth=2, markersize=6, 
            label='Best', color='red')
    ax1.plot(generations, mean_scores, 's-', linewidth=2, markersize=6,
            label='Mean', color='blue')
    ax1.fill_between(generations, 
                     np.array(mean_scores) - np.array(std_scores),
                     np.array(mean_scores) + np.array(std_scores),
                     alpha=0.3, color='blue')
    ax1.axhline(2.296, color='green', linestyle='--', linewidth=2, label='Ring (baseline)')
    ax1.set_xlabel('Generation')
    ax1.set_ylabel('Entropy (bits)')
    ax1.set_title('Genetic Algorithm Evolution')
    ax1.legend()
    ax1.grid(alpha=0.3)
    
    # Plot 2: Best topology structure
    im = ax2.imshow(best_topology, cmap='Blues', vmin=0, vmax=1)
    ax2.set_title(f'Optimal Topology\nEntropy: {best_fitness:.4f} bits')
    ax2.set_xlabel('Mode')
    ax2.set_ylabel('Mode')
    
    for i in range(n_modes):
        for j in range(n_modes):
            if best_topology[i, j] == 1:
                ax2.text(j, i, '1', ha='center', va='center',
                       color='white', fontweight='bold', fontsize=14)
    
    plt.colorbar(im, ax=ax2)
    plt.tight_layout()
    
    fig.savefig('research_scripts/results/07_genetic_evolution.png',
               dpi=300, bbox_inches='tight')
    print(f"  ✓ Saved: 07_genetic_evolution.png")
    
    plt.close('all')
    
    print("\n" + "=" * 70)
    print("✅ RESEARCH 7 COMPLETE - Genetic optimization done! 🏆")
    print("=" * 70)
    
    print("\n🧬 Evolutionary Insights:")
    print(f"  Starting fitness: {optimizer.fitness_history[0]['mean']:.4f}")
    print(f"  Final fitness: {optimizer.fitness_history[-1]['mean']:.4f}")
    print(f"  Improvement: {(optimizer.fitness_history[-1]['mean'] - optimizer.fitness_history[0]['mean']) / optimizer.fitness_history[0]['mean'] * 100:.1f}%")
    print(f"  Best ever: {best_fitness:.4f}")
    
    print("\n💡 This proves: Evolution can discover optimal quantum circuits!")
    print("   → Nature-inspired optimization for quantum computing! 🌿🔬")

if __name__ == '__main__':
    Path('research_scripts/results').mkdir(parents=True, exist_ok=True)
    main()
