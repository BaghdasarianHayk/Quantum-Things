# Implementation Plan

- [x] 1. Set up project structure and dependencies



  - Create directory structure: src/{optics,experiments,io}, notebooks/, tests/
  - Create requirements.txt with all dependencies (numpy, scipy, pandas, matplotlib, tqdm, joblib, pytest, jupyter)
  - Create setup files: README.md, LICENSE, .gitignore
  - _Requirements: 1.1, 1.2_




- [ ] 2. Implement configuration module
  - Create src/__init__.py and src/config.py
  - Implement ExperimentConfig dataclass with all parameters (topology, noise, runs, output)



  - Implement validation method for config parameters
  - Implement from_dict, from_json, to_dict methods for config serialization
  - _Requirements: 2.1, 2.2, 2.4_

- [ ] 3. Implement beam splitter component
  - Create src/optics/__init__.py and src/optics/bs.py
  - Implement create_beam_splitter() function with 50/50 matrix: (1/√2)[[1,i],[i,1]]
  - Implement verify_unitarity() function to check U†U = I
  - Document physical model and conventions in docstrings
  - _Requirements: 3.1, 3.4_




- [ ]* 3.1 Write unit tests for beam splitter
  - Create tests/test_bs.py
  - Test unitarity of BS matrix
  - Test 50/50 splitting ratio
  - Test phase relationships
  - _Requirements: 9.1_

- [ ] 4. Implement phase shifter component
  - Create src/optics/phases.py
  - Implement create_phase_shift() for diagonal phase matrices
  - Implement add_phase_noise() with Gaussian noise using numpy.random.Generator
  - Implement create_polarization_rotation() for Pauli rotations



  - Document noise models in docstrings
  - _Requirements: 3.2, 3.3, 3.5_

- [ ]* 4.1 Write unit tests for phase shifter
  - Create tests/test_phases.py
  - Test diagonal structure of phase shift matrices
  - Test noise distribution properties
  - Test polarization rotation unitarity
  - _Requirements: 9.1_

- [ ] 5. Implement topology builder
  - Create src/optics/topology_builder.py
  - Implement TopologyBuilder class with __init__ and build_unitary() method
  - Implement _build_linear() for sequential BS chain
  - Implement _build_loop() for cyclic topology with feedback
  - Implement _build_cross() for cross-connections



  - Implement _build_random() with reproducible seed-based generation
  - Implement _build_custom() to load adjacency matrix from dict/JSON
  - Verify unitarity of final system matrix
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_

- [ ]* 5.1 Write unit tests for topology builder
  - Create tests/test_topology.py
  - Test matrix dimensions for each topology type
  - Test unitarity of complete system matrix
  - Test reproducibility of random topology with same seed
  - Test custom topology loading
  - _Requirements: 9.2_

- [-] 6. Implement metrics module

  - Create src/experiments/__init__.py and src/experiments/metrics.py
  - Implement compute_shannon_entropy() with formula H = -Σ p_i log₂(p_i)
  - Implement compute_geometric_phase() for closed loop unitaries
  - Implement compute_kl_divergence() with formula D_KL = Σ p_i log(p_i/q_i)
  - Implement compute_fidelity() with formula F = |⟨ψ₁|ψ₂⟩|²
  - Document all formulas and physical meaning in docstrings
  - _Requirements: 7.1, 7.2, 7.3, 7.4_

- [ ]* 6.1 Write unit tests for metrics
  - Create tests/test_metrics.py
  - Test entropy for uniform distribution
  - Test KL-divergence for identical distributions (should be 0)
  - Test fidelity for identical states (should be 1)
  - Test geometric phase calculation
  - _Requirements: 9.5_

- [x] 7. Implement single photon experiment

  - Create src/experiments/single_photon.py
  - Implement ExperimentResult dataclass
  - Implement SinglePhotonExperiment class with __init__ and run() method
  - Implement _create_initial_state() to create |0⟩ = [1,0,0,...]
  - Implement _apply_noise() to add phase and polarization noise to unitary
  - Implement _compute_output_state() to calculate |ψ_out⟩ = U|ψ_in⟩
  - Implement _compute_probabilities() to calculate P_i = |amplitude_i|²
  - Verify probability normalization (sum = 1)
  - Integrate metrics calculation into run() method
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [ ]* 7.1 Write unit tests for single photon experiment
  - Create tests/test_single_photon.py
  - Test initial state creation
  - Test probability normalization
  - Test noise application
  - Test output state computation
  - _Requirements: 9.3_

- [x] 8. Implement I/O module for saving results


  - Create src/io/__init__.py and src/io/save_results.py
  - Implement save_results_csv() to save results with columns: run_id, topology, seed, params, amplitudes, probabilities, metrics (JSON strings)
  - Implement save_results_npz() to save binary format with arrays
  - Implement save_metadata() to save Python version, library versions, timestamp, config
  - _Requirements: 6.2, 6.3, 1.3, 1.4_



- [ ] 9. Implement I/O module for loading results
  - Create src/io/load_results.py
  - Implement load_results_csv() to load CSV into pandas DataFrame
  - Implement load_results_npz() to load binary format
  - Implement load_metadata() to load metadata JSON
  - _Requirements: 6.2_

- [ ]* 9.1 Write unit tests for I/O operations
  - Create tests/test_io.py
  - Test CSV save and load round-trip
  - Test NPZ save and load round-trip
  - Test metadata save and load
  - Test JSON serialization of complex data

  - _Requirements: 9.1_

- [x] 10. Implement CLI script

  - Create run_experiment.py in project root
  - Implement argument parser with all CLI arguments (--config, --n_runs, --out_dir, --seed, --parallel, --n_jobs, --topology, --n_bs, --phase_noise, --polarization_noise, --save_plots)
  - Implement main() function to orchestrate experiment runs
  - Implement single run execution function
  - Implement parallel execution using joblib with progress bar (tqdm)
  - Implement logging of execution metadata
  - Add error handling and user-friendly error messages
  - _Requirements: 2.2, 6.1, 6.4, 6.5, 1.3_

- [ ]* 10.1 Write integration test for CLI
  - Create tests/test_cli.py
  - Test CLI execution with minimal parameters
  - Test parallel execution
  - Test output file creation
  - _Requirements: 9.6_



- [ ] 11. Create visualization utilities
  - Create src/experiments/visualization.py (or add to metrics.py)
  - Implement plot_probability_bar_chart() for output probabilities
  - Implement plot_amplitude_heatmap() for real/imaginary parts
  - Implement plot_noise_sweep() for metrics vs noise level
  - Implement plot_topology_comparison() for comparing different topologies
  - Configure matplotlib style for publication-quality plots


  - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.6_

- [ ] 12. Create Jupyter notebook demo
  - Create notebooks/demo.ipynb
  - Add setup cell with imports and configuration
  - Add Example 1: Single run with linear topology and visualization
  - Add Example 2: Comparison of 4 topologies (linear, loop, cross, random)
  - Add Example 3: Noise sweep analysis with plots
  - Add Example 4: Custom topology from adjacency matrix
  - Add Example 5: Geometric phase calculation for loop topology


  - Add visualization section with all plot types
  - Add export section to save results to CSV
  - _Requirements: 8.5, 10.2_

- [ ] 13. Write comprehensive README
  - Create README.md with project description and scientific context
  - Add installation instructions (pip install -r requirements.txt)
  - Add quick start examples for CLI usage
  - Add examples for notebook usage


  - Document output file formats (CSV columns, NPZ structure)
  - Add section on physical models and conventions
  - Add troubleshooting section
  - Add references to relevant papers/concepts
  - _Requirements: 10.1_

- [ ] 14. Create example outputs
  - Create examples/ directory
  - Run 5-10 example experiments with different configurations
  - Save example CSV and NPZ files
  - Generate example plots
  - Document example scenarios in examples/README.md
  - _Requirements: 10.4_


- [ ]* 15. Write end-to-end integration test
  - Create tests/test_end_to_end.py
  - Test complete workflow: config → experiment → save → load
  - Test multiple runs with different seeds
  - Test parallel execution
  - Verify output file integrity
  - _Requirements: 9.6_

- [x] 16. Add project metadata files

  - Create LICENSE file (MIT or appropriate license)
  - Create .gitignore for Python projects (venv/, __pycache__/, *.pyc, results/, .ipynb_checkpoints/)
  - Add docstrings to all modules with usage examples
  - Ensure all functions have type hints
  - _Requirements: 1.1, 9.5, 9.6_

- [x] 17. Final validation and documentation



  - Run all tests with pytest and ensure they pass
  - Verify CLI works with all argument combinations
  - Verify notebook runs end-to-end without errors
  - Check code style with flake8 or black
  - Verify all requirements are met
  - Update README with any final notes
  - _Requirements: 9.4, 10.1, 10.3_
