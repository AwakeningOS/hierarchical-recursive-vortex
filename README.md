# Hierarchical Recursive Vortex (HRV)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24748125.svg)](https://doi.org/10.5281/zenodo.24748125)

- **Preprint (Zenodo DOI)**: [`10.5281/zenodo.24748125`](https://doi.org/10.5281/zenodo.24748125) ([Zenodo Record](https://zenodo.org/records/24748125), Concept DOI: [`10.5281/zenodo.24748124`](https://doi.org/10.5281/zenodo.24748124))
- **Full Raw Ablation Archive (`>50 MiB` JSONs for `v1`, `v2`, `v2.1`)**: Hosted permanently in `hierarchical_recursive_vortex_reproducibility_v2_1.tar.xz` on the Zenodo record above.

> **Status (`2026-12-02`)**: Part I exact mathematical proofs (`HRV-T1`–`HRV-T6`), Part II closed multi-agent engines across **`HRV v1` (`120` runs)**, **`HRV v2` (`136` runs)**, and oracle-free **`HRV v2.1` (`136` runs + `fixed_18_ops` baseline + `68,570`-state exhaustive BFS ceiling proof)**, **`38/38` unit/resume/invariant tests**, and independent deterministic replay verifiers (`120/120` v1 + `136/136` v2 + `136/136` v2.1 full-state SHA-256 replays, `7,714/7,714` zero-oracle CRC-16 decodes with `0` false accepts) **completed and verified**.

## Relation to Paper 1 (*Inductive Closed Vortex*, ICV)
- **Predecessor**: *Inductive Closed Vortex (ICV): Reachable-Dimension Growth, Quadratic-Norm Conservation, and Syntactic Generator Self-Modification in Closed Hybrid Dynamical Systems*
  - Zenodo DOI: `https://doi.org/10.5281/zenodo.24733257`
  - GitHub: `https://github.com/AwakeningOS/inductive-closed-vortex`
- **Core Advance in HRV (`v1`, `v2`, `v2.1`)**:
  - Starts from a **vortex-free initialized fluid state** ($\mathcal{V}_0 = \varnothing$, four pre-partitioned 6D fluid patches in simulation), nucleates self-maintaining vortices via nonlinear skew-symmetric circulation concentration (`HRV-T6`), evolves moving orthogonal elementary vs. nested projectors (`HRV-T1, T2`) on separated containment ($\mathcal{C}_t$), versioned event-lineage DAG ($\mathcal{L}_t$), and lateral interaction graph ($\mathcal{G}_t$), applies 4-criteria causal coordinator-selection gates (`HRV-E3`), characterizes exact upward noisy restoration vs. bounded-width Markov reset under finite quadratic budget $E_0$ (`HRV-T5, E6`), and evaluates multi-generational library evolution on a controlled synthetic bit-register skill benchmark (`7`-op in `v1`, `18`-op in `v2/v2.1`) with oracle-free **CRC-16-CCITT** AST+lineage upward transmission (`v2.1`). Direct physical compilation of learned macros into skew-adjoint generators $J_v = A_v - A_v^\dagger$ is deferred to **HRV v3**.

## Repository Structure
- `src/hrv_theory/` — Exact symbolic, rational (`Fraction`/`SymPy`), and 90-digit `mpmath` certificates for `HRV-T1`–`HRV-T6` (`channel.py`, `verify.py`).
- `src/hrv_engine/` — `HRV v1` closed emergent universe, 7-op DSL, 4D receptor, 15-arm ablation runner (`120` runs), and deterministic verifier.
- `src/hrv_v2/` — `HRV v2` 18-op DSL, *Stitch* MDL compression, dissolution bequest & ETI merge, 16D predictive receptor (`d_max=5`), adaptive 5-op meta-policy, 17-arm ablation runner (`136` runs), and verifier.
- `src/hrv_v2_1/` — `HRV v2.1` Major Revision: oracle-free self-contained AST + lineage bitstream codec with 16-bit **CRC-16-CCITT** (`codec.py`, `MAX_RETRANSMITS=4`), zero-search `fixed_18_ops` baseline, paired two-sided exact binomial sign tests (`hrv_v2_1_stats.json`), 17-arm runner (`136` runs), and independent CRC-16 verifier (`verify.py`).
- `tests/` — `38` unit, theorem, atomic-resume, CRC-16 1-bit flip rejection, and counterfactual ablation tests (`16` v1 + `10` v2 + `12` v2.1).
- `docs/`
  - [`docs/HRV_THEORY_PROOFS.md`](docs/HRV_THEORY_PROOFS.md) — Complete proofs for `HRV-T1` through `HRV-T6`.
  - [`docs/HRV_EMPIRICAL_AUDIT.md`](docs/HRV_EMPIRICAL_AUDIT.md) — `HRV v1` (`120` runs) empirical audit.
  - [`docs/HRV_V2_AUDIT.md`](docs/HRV_V2_AUDIT.md) & [`docs/HRV_V2_SPEC.md`](docs/HRV_V2_SPEC.md) — `HRV v2` (`136` runs) specification and audit.
  - [`docs/HRV_V2_1_REVISION_AUDIT.md`](docs/HRV_V2_1_REVISION_AUDIT.md) — `HRV v2.1` (`136` runs) Major Revision audit, `fixed_18_ops` ceiling, and exact paired sign tests.
  - [`docs/HRV_MASTER_SPEC.md`](docs/HRV_MASTER_SPEC.md) & [`docs/HRV_LITERATURE_SURVEY.md`](docs/HRV_LITERATURE_SURVEY.md) — Design specification and primary literature survey.
- `paper/` — English (`PAPER_EN.md`), Japanese (`PAPER_JA.md`), and LaTeX (`main.tex`) manuscripts.
- `results/`
  - `results/`: `hrv_part1_theorems.json`, `hrv_part2_ablations.json`, `hrv_resume_gate.json`, `hrv_verification.json`, `hrv_unit_tests.txt`, `SHA256SUMS`.
  - `results/v2/`: `hrv_v2_ablations.json`, `hrv_v2_resume_gate.json`, `hrv_v2_verification.json`, `hrv_v2_unit_tests.txt`, `SHA256SUMS`.
  - `results/v2_1/`: `hrv_v2_1_ablations.json`, `hrv_v2_1_stats.json`, `hrv_v2_1_ceiling_bfs.json` (`68,570`-state exhaustive BFS ceiling proof), `hrv_v2_1_resume_gate.json`, `hrv_v2_1_verification.json`, `hrv_v2_1_unit_tests.txt`, `SHA256SUMS`.

## Quick Verification Commands
```bash
python -B -m unittest discover -s tests -v
python -B -m src.hrv_theory.verify --out results/hrv_part1_theorems.json
python -B -m src.hrv_engine.verify --dir results --workers 8
python -B -m src.hrv_v2.verify --dir results/v2 --workers 8
python -B -m src.hrv_v2_1.verify --dir results/v2_1 --workers 8
sha256sum -c results/SHA256SUMS results/v2/SHA256SUMS results/v2_1/SHA256SUMS
```
