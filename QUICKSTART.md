# Quick Start Guide

## Installation (2 minutes)

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt
```

## Run Your First Experiment (30 seconds)

```bash
python run_experiment.py --n_runs 5 --topology linear --n_bs 3
```

Expected output:
```
==============================================================
Photonic Topology Experiment
==============================================================
Topology: linear
Beam splitters: 3
Modes: 6
...
Results saved:
  csv: results/results.csv
  npz: results/results.npz
  metadata: results/results_metadata.json
```

## View Results

### Option 1: Jupyter Notebook (Interactive)

```bash
jupyter notebook notebooks/demo.ipynb
```

### Option 2: Python Script

```python
from src.io.load_results import load_experiment_results

results = load_experiment_results('results')
df = results['csv']
print(df[['run_id', 'topology']].head())
```

## Common Use Cases

### 1. Compare Topologies

```bash
# Run for each topology
for topology in linear loop cross random; do
    python run_experiment.py --topology $topology --n_bs 3 --n_runs 10 \
        --out_dir results/${topology}
done
```

### 2. Noise Sensitivity Study

```bash
# Sweep phase noise from 0 to 0.5 rad
python run_experiment.py --topology loop --n_bs 4 --n_runs 50 \
    --phase_noise 0.1 --out_dir results/noise_01

python run_experiment.py --topology loop --n_bs 4 --n_runs 50 \
    --phase_noise 0.3 --out_dir results/noise_03
```

### 3. Large-Scale Parallel Run

```bash
python run_experiment.py --topology random --n_bs 5 --n_runs 1000 \
    --parallel --n_jobs 8 --out_dir results/large_scale
```

## Next Steps

1. **Explore the notebook**: `notebooks/demo.ipynb` has 6 detailed examples
2. **Read the docs**: `README.md` has full API documentation
3. **Check examples**: `examples/README.md` shows output formats
4. **Run tests**: `pytest tests/` to verify installation

## Troubleshooting

**Problem**: Import errors
```bash
# Solution: Run from project root
cd photonic_topology_project
python run_experiment.py ...
```

**Problem**: Slow execution
```bash
# Solution: Enable parallel processing
python run_experiment.py --parallel --n_jobs 4 ...
```

**Problem**: Out of memory
```bash
# Solution: Reduce beam splitters or runs
python run_experiment.py --n_bs 4 --n_runs 10 ...
```

## Key Parameters

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| `--topology` | Circuit topology | linear | linear, loop, cross, random, custom |
| `--n_bs` | Number of beam splitters | 3 | 1-8 (practical) |
| `--phase_noise` | Phase noise std (rad) | 0.0 | 0.0-1.0 |
| `--n_runs` | Number of runs | 1 | 1-10000+ |
| `--seed` | Random seed | 42 | any int |
| `--parallel` | Enable parallel | False | flag |

## Getting Help

- **Documentation**: See `README.md`
- **Examples**: See `examples/README.md`
- **Issues**: Open GitHub issue
- **API**: Check docstrings in source code

Happy simulating! 🔬✨
