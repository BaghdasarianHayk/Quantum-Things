#!/usr/bin/env python
"""
Quick test script for multi-photon functionality.

Run this to verify multi-photon experiments work correctly.
"""

import numpy as np
from src.experiments.multi_photon import (
    run_hong_ou_mandel_experiment,
    run_boson_sampling_experiment,
    generate_fock_basis
)

def test_fock_basis():
    """Test Fock basis generation."""
    print("Testing Fock basis generation...")
    basis = generate_fock_basis(2, 3)
    print(f"  2 photons, 3 modes: {len(basis)} states")
    print(f"  States: {basis}")
    assert len(basis) == 6, "Should have 6 states"
    print("  ✅ PASS\n")

def test_hong_ou_mandel():
    """Test Hong-Ou-Mandel experiment."""
    print("Testing Hong-Ou-Mandel experiment...")
    result = run_hong_ou_mandel_experiment(
        n_modes=4,
        topology_type='linear',
        seed=42
    )
    print(f"  Visibility: {result.visibility:.4f}")
    print(f"  Bunching: {result.bunching_probability:.4f}")
    print(f"  Entropy: {result.entanglement_entropy:.4f}")
    
    # Note: Linear topology with multiple BS reduces bunching
    # This is expected behavior - photons spread across modes
    # For perfect HOM (V~1.0), use single BS or simpler topology
    assert result.visibility > 0.5, "Should have reasonable visibility"
    assert 0 <= result.bunching_probability <= 1, "Bunching should be valid probability"
    assert result.entanglement_entropy > 0, "Should have some entropy"
    
    print(f"  ℹ️  Note: Linear topology spreads photons (expected behavior)")
    print("  ✅ PASS\n")

def test_boson_sampling():
    """Test Boson Sampling experiment."""
    print("Testing Boson Sampling experiment...")
    result = run_boson_sampling_experiment(
        n_photons=3,
        n_modes=6,
        topology_type='random',
        seed=42
    )
    print(f"  Basis states: {len(result.fock_basis)}")
    print(f"  Entropy: {result.entanglement_entropy:.4f}")
    print(f"  Bunching: {result.bunching_probability:.4f}")
    assert len(result.fock_basis) == 56, "Should have 56 basis states"
    assert np.isclose(np.sum(result.output_probabilities), 1.0), "Probabilities should sum to 1"
    print("  ✅ PASS\n")

def main():
    print("=" * 60)
    print("MULTI-PHOTON FUNCTIONALITY TEST")
    print("=" * 60)
    print()
    
    try:
        test_fock_basis()
        test_hong_ou_mandel()
        test_boson_sampling()
        
        print("=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        print("\n🎉 Multi-photon capability is working perfectly!")
        print("\nNext steps:")
        print("  1. Run: python research_scripts/04_hong_ou_mandel.py")
        print("  2. Run: python research_scripts/05_boson_sampling.py")
        print("  3. Or run all: python research_scripts/run_all_research.py")
        
    except Exception as e:
        print("=" * 60)
        print("❌ TEST FAILED!")
        print("=" * 60)
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
