# Codex (`gpt-6.2-astra`) Execution & Adversarial Audit Brief — Hierarchical Recursive Vortex (HRV)

> **Ready for launch upon Codex quota reset (`14:07 JST`)**.
> Read `docs/HRV_MASTER_SPEC.md`, `docs/HRV_LITERATURE_SURVEY.md`, `/home/youthk/.codex-clean/context/CURRENT_RULES.json`, and `/home/youthk/.codex-clean/skills/experiment-research-check/SKILL.md` in full before writing a single line of code.

---

## 0. Non-Negotiable Operating Constraints
1. **Compute Placement (`R005` + Explicit User GPU Authorization)**:
   - **USER OVERRIDE (`2026-12-02 16:15 JST`)**: The user explicitly authorized using **Main GPU (`NVIDIA GeForce RTX 3090`, currently 0% idle)** via `/home/youthk/.local/share/venvs/llm-cu130-py312/bin/python`!
   - **Strict `R005` Hardware Rules Still Apply**:
     - Run **at most ONE GPU job at a time** on Main, keeping VRAM **$\le 22\text{ GB}$**.
     - **NEVER create, execute, or propose any GPU power-limit commands/APIs/scripts** (260W power limit is strictly fixed).
     - You may freely use **Main GPU (`RTX 3090`)** for batched tensor / FP64 projector / multi-seed dynamical simulations and/or **`ssh mini` CPU** (`/mnt/hdd1t/hierarchical_recursive_vortex_20261202` via `/mnt/hdd1t/EMBEDDINGGEMMA2_EXPERIMENT_SEARCH_20261007/venv/bin/python` or `/home/agent/venvs/mcs-cpu-py314/bin/python`, `16` cores, `29 GiB` RAM) for independent CPU verification, `mpmath` high-precision checks, and parallel sweeps.
2. **File Safety & Checkpointing (`R006`)**:
   - Never delete files (`rm` / `rsync --delete` forbidden; sync strictly via `rsync -a`).
   - Do NOT touch `/home/youthk/.gemini/antigravity/scratch/inductive-closed-vortex` or `/run/media/youthk/HD-LCU3`.
   - Implement **atomic checkpointing + exact `--resume` deterministic continuation** (saving $\Phi$, $R_{\mathrm{pool}}$, $\mathcal{C}_t$, $\mathcal{L}_t$, $\mathcal{G}_t$, all $V_v$ projectors/grammars/histories, and all RNG states) **and verify zero-error `--resume` equivalence in unit tests BEFORE running the full multi-seed ablation suite**.
3. **Scientific Honesty (`AGENTS.md` + `experiment-research-check`)**:
   - **Zero placeholders, zero hardcoded winning parameters, zero rigged baselines**.
   - Keep strict separation between **Part I (exact mathematical theorems & constructively verified invariants)** and **Part II (emergent hybrid HRV engine & multi-seed counterfactual ablations)**.
   - Report **every** positive, mixed, and negative finding directly from primary JSON outputs with SHA-256 manifests.
   - Do NOT spawn subagents (`R009`).

---

## 1. Mission Overview
Implement, mathematically prove, and empirically audit **Hierarchical Recursive Vortex (HRV)** in `/home/youthk/.gemini/antigravity/scratch/hierarchical-recursive-vortex` (mirrored to `mini:/mnt/hdd1t/hierarchical_recursive_vortex_20261202`), covering **all 6 Part I theorems (`HRV-T1`–`HRV-T6`)** and **all 8 Part II emergent capabilities & ablations (`HRV-E1`–`HRV-E8`)** specified in `docs/HRV_MASTER_SPEC.md`.

---

## 2. Critical Mathematical Traps You Must Handle Explicitly

### Trap 1 — Zero Double Counting & Projector Preservation (`HRV-T1`, `HRV-T2`)
- Distinguish each vortex's **elementary projector** $P_v^{\mathrm{elem}} = P_v^{\mathrm{core}} + P_v^{\mathrm{act}}$ from its **nested containment projector** $P_v^{\mathrm{tot}} = P_v^{\mathrm{elem}} + \sum_{w \prec_{\mathcal{C}_t} v} P_w^{\mathrm{elem}}$.
- Enforce mutual orthogonality across $\{P_{\mathrm{fluid}}\} \cup \{P_v^{\mathrm{elem}}\}_{v \in \mathcal{V}_t}$ so
  $$E_0 = \|\Phi_{\mathrm{fluid}}\|^2 + R_{\mathrm{fluid}} + \sum_{v \in \mathcal{V}_t} \big(\|c_v\|^2 + \|z_v\|^2 + R_v\big)$$
  holds to machine precision (`<= 1e-13` in FP64) across continuous evolution, lateral $\mathcal{G}_t$ coupling, Top-down fission, Bottom-up ETI pooling, core-plasticity rotation, and vortex dissolution!
- Evolve moving projectors continuously via **Lax–Kato commutator / Cayley-orthogonalized skew-adjoint flow** $\dot{P}_\alpha = [K, P_\alpha]$ ($K^\dagger = -K$) so $P_\alpha^\dagger = P_\alpha$, $P_\alpha^2 = P_\alpha$, and $P_\alpha P_\beta = 0$ never drift.
- Represent $\mathcal{L}_t$ as a **time-stamped bipartite event DAG** so repeated differentiation $\leftrightarrow$ integration cycles never create directed cycles.

### Trap 2 — Primordial Fluid Nucleation & Distinguishing $V_0$ from $\max(\mathcal{C}_t)$ (`HRV-T6`)
- Start at $t = 0$ with **zero vortices** ($\mathcal{V}_0 = \varnothing$, $P_{\mathrm{fluid}}(0) = I$).
- Formulate and verify `HRV-T6`: nonlinear skew-symmetric triad/quartic fluid interactions $\dot{\Phi} = \mathcal{J}_{\mathrm{fluid}}(\Phi)\Phi$ spontaneously concentrate persistent coherent circulation in a subspace that passes the universal self-maintenance threshold to nucleate $V_0$—and show explicitly that subsequent Bottom-up integration can create a higher-level vortex $V_{\mathrm{sup}}$ above $V_0$ ($V_0 \prec_{\mathcal{C}_t} V_{\mathrm{sup}}$), proving $V_0$ need not remain the permanent top of $\mathcal{C}_t$.

### Trap 3 — Upward Local Error Restoration vs. Correlated Reconvergent Wires (`HRV-T5`)
- Do **NOT** misapply Evans–Kenyon–Peres–Schulman (2000) ($b(1-2p)^2 > 1$, root-to-leaf broadcast with global leaf ML decoding) to local bottom-up return!
- Prove and numerically verify the **three-way theorem for `HRV-T5`** (connecting von Neumann 1956, Hajek & Weller 1991, and Makur–Mossel–Polyanskiy 2020 `arXiv:1811.03946`):
  1. **Deterministic spotlight threshold**: Per-hop error $\le \sigma < D/2$ with spotlight amplitude $D = \Theta(\sqrt{B_{\mathrm{spot}}/w})$ gives exact return from arbitrary finite depth $L$.
  2. **Bounded-width impossibility for $L \to \infty$**: Under i.i.d. wire/gate flip probability $p > 0$, a naive $1 \to 3 \to 1$ chain (or any upward relay of uniformly bounded width $w_k \le W_{\max}$) has correlated post-collapse errors / finite-state Markov mixing, forcing $I(X_L; Y_{\mathrm{top}}) \to 0$ exponentially as $L \to \infty$ even when $p < 1/6$!
  3. **Multiplexed / Disjoint-Tree Local 3-MAJ Restoration for $p < 1/6$ under Finite $E_0$**:
     - On disjoint 3-ary witness trees, recursive 3-MAJ $r_k = p + (1-2p)q_k,\; q_{k+1} = 3r_k^2 - 2r_k^3$ preserves bounded error at arbitrary depth iff $p < 1/6$ (and fails for $p \ge 1/6$).
     - For a **single** leaf discovery at arbitrary finite depth $L$ without pre-existing leaf copies, von Neumann / random-bipartite multiplexed bundles of width $w(L,\delta) = \Theta(\log(L/\delta))$ combined with **sequential spotlight activation** ($m_{\mathrm{active}}$ gates active at a time within $B_{\mathrm{spot}}$, waiting relays stored on polynomial quiescent budget $w_j \propto j^{-2}$) achieve upward return error $\le \delta$ for any $p < 1/6$ while strictly respecting global norm $E_0$! Quantify exact latency $T(L,\delta)$ and quiescent storage limits.

### Trap 4 — Honest Causal Evaluation of ETI (`HRV-E3`) and Cumulative Library Growth (`HRV-E7`, `HRV-E8`)
- In `HRV-E3`, require all 4 conditions (Non-degeneracy $d_{\mathrm{eff}} > d_{\min}$, MDL synergy $\Delta L > 0$ *including* coordinator/channel overhead, clamp intervention $\Delta Q_{\mathrm{causal}} = Q_{\mathrm{intact}} - Q_{\mathrm{disabled}} > 0$ from identical snapshot, and perturbation self-repair) and compare directly against `top_down_only` and `corr_only_fusion`.
- In `HRV-E4 / E7 / E8`, interacting vortices do NOT experience i.i.d. environments; therefore **all claims of generative improvement $\mathcal{A}_B(G_{t+1}) \supsetneq \mathcal{A}_B(G_t)$ MUST be evaluated via frozen common-snapshot counterfactual interventions under an identical finite search budget $B$**, checking both **zero-regression** ($\mathcal{A}_B(G_t) \subseteq \mathcal{A}_B(G_{t+1})$) and **strict discovery of compound cross-lineage capabilities** unreachable by $G_0$ or `random_macro` within budget $B$.

---

## 3. Required Repository Layout & Deliverables
- `src/hrv_theory/` — Constructive implementations & `mpmath`/exact verifiers for `HRV-T1` through `HRV-T6`.
- `src/hrv_engine/` — Full emergent HRV engine integrating fluid $\Phi$, $(\mathcal{C}_t, \mathcal{L}_t, \mathcal{G}_t)$, Lax–Kato projectors, 4-criteria causal ETI, 5-criteria receptor growth, noisy upward channels, compositional library distillation, meta-rule $\mathcal{E}_v$, atomic `--resume` checkpoints, and CLI runner + ablation flags (`HRV-E1`–`HRV-E8`).
- `tests/` — Comprehensive unit & invariant test suite (`test_hrv_theorems.py`, `test_hrv_engine.py`, `test_hrv_resume.py`, `test_hrv_ablations.py`).
- `results/` — Primary JSON outputs (`hrv_part1_theorems.json`, `hrv_part2_ablations.json`), independent deterministic verifier (`python -m src.hrv_engine.verify`), and `SHA256SUMS`.
- `docs/HRV_THEORY_PROOFS.md` & `docs/HRV_EMPIRICAL_AUDIT.md` — Complete mathematical proofs and brutally honest multi-seed experimental tables.
