# Photonic Quantum Circuit - Lab Implementation Brief

## What We Did

Used genetic algorithm (187,500 evaluations) to find optimal 6-mode photonic circuit topology for Boson Sampling quantum supremacy experiments.

## Optimal Topology Found

**Configuration**: 6 optical modes, 10 beam splitters
**Performance**: 2.5692 bits entropy (11.9% better than hand-designed, 99.4% of theoretical maximum)
**Quantum Advantage**: 5.95x harder to simulate classically than uniform distribution

## Adjacency Matrix (Connection Map)

```
Mode connections:
  Mode 0 ↔ Modes [1, 2, 3]     (3 beam splitters)
  Mode 1 ↔ Modes [0, 2, 3, 5]  (4 beam splitters) 
  Mode 2 ↔ Modes [0, 1, 4]     (3 beam splitters)
  Mode 3 ↔ Modes [0, 1, 4, 5]  (4 beam splitters)
  Mode 4 ↔ Modes [2, 3, 5]     (3 beam splitters)
  Mode 5 ↔ Modes [1, 3, 4]     (3 beam splitters)

Total: 10 beam splitters (50/50 splitting ratio)
```

## Physical Requirements

- **6 optical waveguides** (modes)
- **10 directional couplers** (50/50 beam splitters)
- **Single-photon sources** (quantum dots or SPDC)
- **Single-photon detectors** (APDs or SNSPDs)
- **Platform**: Silicon photonics, LiNbO3, or integrated optics chip

## Expected Results

- **Output entropy**: 2.57 bits (maximum randomness)
- **Boson Sampling**: Hard to simulate classically
- **Quantum supremacy**: Demonstrates computational advantage

## Key Question for AI

How do I physically implement this 6-mode, 10-beam-splitter photonic circuit topology on an integrated photonics chip (silicon or LiNbO3) for Boson Sampling experiments? Include:
1. Chip layout design
2. Beam splitter placement
3. Waveguide routing
4. Input/output coupling
5. Fabrication process
6. Testing procedure
