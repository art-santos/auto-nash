# Open Nash Formal Proof

This directory contains the formal mathematical proof of the Open Nash architecture, written in Lean 4.

## Prerequisites
To compile and verify this proof locally, you need the Lean 4 toolchain and `Mathlib`.

1. Install `elan` (the Lean version manager):
   ```bash
   curl https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -sSf | sh
   ```
2. Restart your terminal or run `source $HOME/.elan/env`.

## Verification
To verify the proof:
1. Initialize a Lean package in this directory (if not already done):
   ```bash
   lake init open_nash_proof
   ```
2. Add `mathlib` to your `lakefile.lean` dependencies.
3. Run the build to formally check the theorems:
   ```bash
   lake build
   ```

If the build completes successfully and produces no errors regarding `open_nash_proof`, Lean has mathematically verified that our Exploitability metric guarantees a Nash Equilibrium.