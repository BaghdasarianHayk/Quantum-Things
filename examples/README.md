# Example Results

This directory contains example outputs from the simulation platform.

## Generating Examples

To generate example outputs:

```bash
cd examples
python generate_examples.py
```

This will create three example directories with results in CSV, NPZ, and metadata JSON formats.

## Example Scenarios

### Example 1: Linear Topology (Baseline)
- **Topology**: Linear chain of beam splitters
- **Beam splitters**: 3 (6 modes)
- **Noise**: None
- **Runs**: 5
- **Purpose**: Baseline single-photon propagation

**Expected behavior**: Photon spreads across output modes with interference patterns determined by the sequential BS chain.

### Example 2: Loop Topology with Noise
- **Topology**: Loop (cyclic with feedback)
- **Beam splitters**: 4 (8 modes)
- **Phase noise**: 0.1 rad std
- **Runs**: 10
- **Purpose**: Study geometric phase and noise sensitivity

**Expected behavior**: Feedback creates non-trivial geometric phase. Noise increases entropy and reduces purity.

### Example 3: Cross Topology
- **Topology**: Cross-connections
- **Beam splitters**: 3 (6 modes)
- **Noise**: None
- **Runs**: 5
- **Purpose**: Analyze interference from cross-connections

**Expected behavior**: Different interference pattern compared to linear, with modes mixing across larger distances.

## Output File Formats

### CSV Format (`results.csv`)
```csv
run_id,topology,seed,params,amplitudes,probabilities,metrics,timestamp,n_modes
0,linear,42,"{...}","[[0.5,0.0],[...]]","[0.25,...]","{...}","2025-01-...",6
```

Fields:
- `run_id`: Sequential run identifier
- `topology`: Topology type
- `seed`: Random seed used
- `params`: JSON with experiment parameters
- `amplitudes`: JSON array of [real, imag] pairs
- `probabilities`: JSON array of output probabilities
- `metrics`: JSON object with computed metrics
- `timestamp`: ISO format timestamp
- `n_modes`: Number of optical modes

### NPZ Format (`results.npz`)
Binary NumPy archive with:
- `amplitudes`: Complex array (n_runs, n_modes)
- `probabilities`: Float array (n_runs, n_modes)
- `metric_shannon_entropy`: Float array (n_runs,)
- `metric_purity`: Float array (n_runs,)
- `metric_participation_ratio`: Float array (n_runs,)
- `config`: JSON string with configuration

### Metadata JSON (`results_metadata.json`)
```json
{
  "timestamp": "2025-01-06T...",
  "python_version": "3.10.0 ...",
  "library_versions": {
    "numpy": "1.24.0",
    "scipy": "1.10.0",
    ...
  },
  "configuration": {...}
}
```

## Reproducing Examples via CLI

```bash
# Example 1: Linear topology
python run_experiment.py --n_runs 5 --topology linear --n_bs 3 --seed 42 \
    --out_dir examples/example_1_linear

# Example 2: Loop with noise
python run_experiment.py --n_runs 10 --topology loop --n_bs 4 \
    --phase_noise 0.1 --seed 42 --out_dir examples/example_2_loop_noise

# Example 3: Cross topology
python run_experiment.py --n_runs 5 --topology cross --n_bs 3 --seed 42 \
    --out_dir examples/example_3_cross
```

## Loading and Analyzing Examples

```python
from src.io.load_results import load_experiment_results
import pandas as pd

# Load CSV results
results = load_experiment_results('examples/example_1_linear')
df = results['csv']

# Analyze metrics
print(df[['run_id', 'topology', 'seed']].head())
print(df['metrics'].apply(lambda x: x['shannon_entropy']).describe())

# Load NPZ for numerical analysis
npz_data = results['npz']
mean_probs = npz_data['probabilities'].mean(axis=0)
print(f"Mean output probabilities: {mean_probs}")
```

## Expected Metrics

### Example 1 (Linear, no noise)
- Shannon entropy: ~1.5-2.0 bits (moderate spread)
- Purity: ~0.3-0.5 (mixed state)
- KL-divergence: N/A (no noise)

### Example 2 (Loop, phase noise 0.1)
- Shannon entropy: ~2.0-2.5 bits (higher due to noise)
- Purity: ~0.2-0.4 (more mixed due to noise)
- KL-divergence: ~0.05-0.15 (noise impact)

### Example 3 (Cross, no noise)
- Shannon entropy: ~1.8-2.2 bits
- Purity: ~0.25-0.45
- Different distribution pattern than linear

## Notes

- All examples use seed=42 for reproducibility
- Results may vary slightly due to floating-point precision
- For production runs, use more runs (n_runs >= 100) for statistical significance
