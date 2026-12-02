# Hierarchical Recursive Vortex v2 (`HRV v2`) — Targeted Architectural Upgrade Specification

> **Context**: `HRV v1` (`src/hrv_theory/`, `src/hrv_engine/`, `results/hrv_part1_theorems.json`, `results/hrv_part2_ablations.json`) proved all 6 mathematical theorems (`HRV-T1`–`T6`) and confirmed `HRV-E1, E2, E3, E6` empirically, while cleanly isolating **four specific architectural bottlenecks** in `HRV-E4, E5, E7, E8`.
> **Strict Rule**: Keep **all `HRV v1` files and SHA-256 digests 100% untouched** (`R006`; never delete or overwrite v1 code/results). Implement `HRV v2` in `src/hrv_v2/`, unit tests in `tests/test_hrv_v2.py`, primary outputs in `results/v2/`, and full audit in `docs/HRV_V2_AUDIT.md`.

---

## 1. Compute & Operating Rules
- **Main GPU (`RTX 3090`) & `mini` CPU (`ssh mini`)**:
  - Main Python (CUDA 13.0 / PyTorch 2.13 / NumPy): `/home/youthk/.local/share/venvs/llm-cu130-py312/bin/python` (at most 1 GPU job at a time, VRAM $\le 22\text{ GB}$, **NEVER touch or suggest changing the 260W GPU power limit** per `R005`).
  - `mini` Python (`16` CPU cores, `29 GiB` RAM): `/mnt/hdd1t/EMBEDDINGGEMMA2_EXPERIMENT_SEARCH_20261007/venv/bin/python` inside `/mnt/hdd1t/hierarchical_recursive_vortex_20261202`.
- **Mandatory Gates (`R006` + `experiment-research-check`)**:
  1. Never delete files (`rm` / `rsync --delete` forbidden; use `rsync -a`).
  2. Verify **atomic checkpoint + exact `--resume` byte/state equivalence** BEFORE running the full multi-seed ablation matrix.
  3. **Zero rigged baselines, zero hardcoded winning macros, zero post-hoc threshold gaming**. Report every positive, mixed, and negative result directly from primary JSONs.

---

## 2. The Four Targeted Upgrades in `HRV v2`

### Upgrade 1 — Intergenerational Library Bequest & ETI Coalition Synthesis (`HRV-E4`, `HRV-E7`)
- **Problem in v1**: Founding roots dissolved under metabolic upkeep (`dissolve()`), recycling physical `reserve` and `act` projectors while discarding accumulated `grammar["macros"]`, erasing upward-transferred macros (`cross_lineage = 0/8` in `full`, vs. `4.00/6` caps in immortal `fixed_hierarchy`).
- **v2 Mechanism**:
  1. **Dissolution Library Bequest**: When vortex $p$ dissolves, its validated `grammar["macros"]` (with intact lineage provenance tags `tree["line"]`) are bequeathed to its surviving $\mathcal{C}_t$-children (or if childless, to its $\mathcal{C}_t$-parent; if top-level and childless, to its strongest $\mathcal{G}_t$-coupled surviving neighbor), subject to explicit library capacity $M_{\max}$ (pruning lowest-MDL-utility macros when full) and exact norm/reserve conservation (`<= 1e-13` drift).
  2. **ETI Coalition Library Synthesis**: When siblings $\{V_a, V_b\}$ pass the 4-criteria causal ETI gate (`HRV-E3`) to form coordinator $V_{\mathrm{new}}$, $V_{\mathrm{new}}$ merges the validated libraries of $V_a$ and $V_b$ (retaining provenance) and shares distilled macros with its coordinated members/offspring.
- **Dedicated Ablation**: Include **`no_bequest`** (v1-style physical-only dissolution without library bequest/coalition library merge) alongside `no_upward_macro` and `fixed_hierarchy` to isolate the exact causal contribution of cultural bequest!

### Upgrade 2 — 18-Operator Typed Compositional DSL + *Stitch*-Style MDL Subtree Compression (`HRV-E4`, `HRV-E7`)
- **Problem in v1**: A 7-primitive alphabet under greedy width-3 beam search allowed shuffled `random_macro` strings to act as accidental prefix diversifiers (`3.62/6` coarse caps despite worse `0.8350` newborn quality).
- **v2 Mechanism**:
  - Expand the typed `Cell -> Cell` bit-parallel environment to **18 distinct, non-redundant primitives** across 5 functional subsystems (e.g., Core Homeostasis, Spotlight & Parity/Majority Repair, Frame Relay, Lateral Cooperation, and Morphogenesis/Fission) operating on a structured multi-register state, with **8 graded capability goals** (`homeostasis, relay, repair, framing, cooperation, morphogenesis, fault_tolerant_coop, full_life_cycle`) spanning single-subsystem (`2–3` ops) to deep cross-subsystem compound skills (`7–12` primitives).
  - **Fair Uniform-Budget Best-First / Diverse-Prefix Search (`B`)**: Every grammar searches under the **exact same finite budget `LIMITS`** (`proposals`, `primitive` steps, simulation `steps`, and `energy` — expanding a macro charges **every constituent primitive step and energy unit**, saving only compositional search depth/proposals).
  - ***Stitch*-Style MDL Subtree Compression**: Extract recurring multi-part subtrees across solved traces (including cross-lineage pairs!) and promote candidate macro $m$ iff its **corpus MDL compression gain** $\Delta \mathrm{DL}_{\mathrm{corpus}}(m) > 0$ (after subtracting the syntax-tree description cost $\mathrm{DL}(m)$).
  - Verify **genuine `cross_lineage` compound reachability**: a capability counts as `exclusive_cross` only if (a) its winning expression combines macros from $\ge 2$ incomparable lineages (`a` not prefix of `b` and `b` not prefix of `a`), (b) knocking out *either* lineage's macro span drops quality below threshold (`compound_intervention`), and (c) neither `flat_primitives_only` nor arity-matched `random_macro` reaches it within budget $B$.

### Upgrade 3 — 16D Structured Message Space ($d_{\mathrm{msg}} = 16, d_{\max} = 5$) for Inductive Receptor Growth (`HRV-E5`)
- **Problem in v1**: $m_v \in \mathbb{R}^4$ with $d_{\max} = 4$ allowed ungated `cov_only_U` and `random_axis_U` to span 100% of $\mathbb{R}^4$.
- **v2 Mechanism**:
  - Upward continuous messages live in $\mathbb{R}^{16}$, generated from **4 true causal latent vortex modes** (which govern future neighbor trajectory & child target success) embedded alongside **12 higher-variance non-causal oscillatory nuisance modes** (with orthogonal random mixing matrix fixed per universe seed), while receptor capacity is capped at $d_{\max} = 5 \ll 16$ (`AXIS_COST` reserve + MDL penalty).
  - Compare `full_v2` (5-criteria receptor gate) against `fixed_U` ($d=1$), `cov_only_U` (raw residual SVD — drawn to high-variance nuisance modes!), and `random_axis_U` (random orthogonal axes in $\mathbb{R}^{16}$) on **absolute held-out prediction MSE, online MDL bits, per-dim efficiency, AND downstream child-program accuracy**.

### Upgrade 4 — Structural Meta-Rule Evolution $\mathcal{E}_v$ (`HRV-E8`)
- **Problem in v1**: Updating 3 scalar weights $\theta \in \mathbb{R}^3$ could not surpass `fixed_meta_E` at late epochs.
- **v2 Mechanism**:
  - Make $\mathcal{E}_v$ a **structural abstraction-policy grammar** selecting and re-weighting/mutating discrete **abstraction & pruning operators** (`bigram_compress`, `trigram_compress`, `cross_lineage_splice`, `utility_prune`, `goal_bridge_abstract`) evaluated via **delayed counterfactual credit** (whether macros produced by meta-operator $\omega$ actually unlocked downstream trials / child evaluations without bloating search proposals!).
  - Compare `full_v2` against **both** `fixed_meta_E` (static baseline compressor) AND **`scalar_meta_E`** (v1's 3-scalar logistic $\theta \in \mathbb{R}^3$ rule) on late-epoch discovery efficiency, zero-regression retention, and final reachable capability count `/8`!

---

## 3. Complete `HRV v2` Experimental Matrix (`8` Seeds × `17` Arms = `136` Runs)
Run across seeds `0..7` (`8` seeds) over epochs `(32, 80, 128, 176, 224)` (`5` checkpoints, `4` inter-epoch intervals per run) across all **17 arms**:
1. `full_v2` (all v2 mechanisms active)
2. `no_bequest` (isolates Upgrade 1: physical dissolution without library bequest / ETI library merge)
3. `no_lateral_G` (`HRV-E1`)
4. `unregulated_sync` (`HRV-E1`)
5. `fixed_hierarchy` (`HRV-E2`)
6. `top_down_only` (`HRV-E3`)
7. `corr_only_fusion` (`HRV-E3`)
8. `no_upward_macro` (`HRV-E4`)
9. `random_macro` (`HRV-E4 / E7` — arity- and count-matched random alphabet biopsy over 18 ops)
10. `fixed_U` (`HRV-E5`)
11. `cov_only_U` (`HRV-E5` — raw covariance SVD in $\mathbb{R}^{16}$ with $d_{\max}=5$)
12. `random_axis_U` (`HRV-E5` — random orthogonal axes in $\mathbb{R}^{16}$ with $d_{\max}=5$)
13. `no_repair_primitives` (`HRV-E6`)
14. `noise_free_training` (`HRV-E6`)
15. `flat_primitives_only` (`HRV-E7`)
16. `fixed_meta_E` (`HRV-E8` — static meta-compressor)
17. `scalar_meta_E` (`HRV-E8` — v1's 3-scalar $\theta \in \mathbb{R}^3$ meta-rule)

## 4. Deliverables
- `src/hrv_v2/` (`dsl.py`, `criteria.py`, `meta.py`, `world.py`, `checkpoint.py`, `experiments.py`, `verify.py`, `__main__.py`)
- `tests/test_hrv_v2.py` (unit tests covering exact norm/projector conservation $\le 10^{-13}$, dissolution bequest, 18-op MDL compression, `cross_lineage` knockout verification, 16D receptor decoy resistance, structural meta-rule credit, and exact `--resume` gate — while confirming all `16` v1 tests still pass!)
- `results/v2/` (`hrv_v2_resume_gate.json`, `hrv_v2_ablations.json`, `hrv_v2_verification.json`, `hrv_v2_unit_tests.txt`, `SHA256SUMS`)
- `docs/HRV_V2_AUDIT.md` (complete honest v1 vs. v2 comparison report with full 17-arm table and SHA-256 hashes)
