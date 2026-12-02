# Hierarchical Recursive Vortex (HRV) — Empirical & Counterfactual Ablation Audit

> **Primary Artifacts Audited**:
> - `results/hrv_part1_theorems.json` (`SHA-256: 22a2ec0df3b2aca05dfb3d5bdfcfbaa427ddd504d70cb43a82d79a752a6c3906`)
> - `results/hrv_part2_ablations.json` (`SHA-256: 9435ad8475c61f53a1c8efb07f821a6ad46f551706da281eb72c82b47411c79a`)
> - `results/hrv_resume_gate.json` (exact `--resume` checkpoint gate at step 53 $\to$ 88, byte-identical digest `0fc9b8d2a5ef328048360badb729a0a3ace7d923d3f2d6d167c5d59821c03aa1`)
> - `results/hrv_verification.json` (independent deterministic verifier `python -m src.hrv_engine.verify` across all `6` theorems, `120` full-state trajectory replays, `3,028` ETI clamp interventions, `43,464` frozen-snapshot budgeted searches, `360` epoch transitions, `26` prebirth snapshots, and `9,464` receptor axis decisions)
> - `results/hrv_unit_tests.txt` (`16/16` unit, invariant, resume, and ablation tests `OK` on both `mini` Python 3.14.4 and `Main` Python 3.12 / PyTorch 2.13)

---

## 1. Executive Summary: What Succeeded, What Traded Off, and What Failed

Following strict primary-evidence discipline, every positive, mixed, and negative result across the `8 seeds × 15 arms = 120 runs` matrix is reported without post-hoc threshold tuning:

1. **Exact Conservation, Orthogonality, Lineage Acyclicity, and `--resume` Determinism (`HRV-T1, T2, E2`) — PASS**:
   - Across all `120` ecological runs (`t = 0..176`), maximum global quadratic ledger drift is **`1.443 × 10⁻¹⁴`**, physical norm drift **`1.443 × 10⁻¹⁴`**, projector partition error **`6.661 × 10⁻¹⁶`**, and moving-frame orthogonality error **`1.332 × 10⁻¹⁵`**.
   - Atomic mid-run checkpointing (`cut = 53 → end = 88`, spanning `8` structural events, `5` ETI audits, and `56` learning trials) reproduces the uninterrupted trajectory bit-for-bit (`byte_equal = true`, `state_equal = true`), and all `120/120` runs pass independent deterministic full-state SHA-256 replay.
2. **Ecological Diversification vs. Synchronization Collapse (`HRV-E1`) — PASS**:
   - Regulated lateral cross-hierarchy coupling (`full`) increases internal environmental standard deviation **2.74×** over `no_lateral_G` (`0.0137` vs. `0.0050`), raises state diversity (`1.0453` vs. `1.0000`), and maintains low synchronization collapse (`3.31%`).
   - Removing phase-repulsive regulation (`unregulated_sync`) triggers **`55.99%` synchronization collapse** and slashes state diversity by **`60.4%`** (`0.4139`), while `no_lateral_G` produces **`0`** Bottom-up ETI candidates (`0/0` audited), confirming lateral interaction is a precondition for Bottom-up individuality transitions.
3. **Metabolic Turnover & Dissolution Recycling (`HRV-E2`) — PASS**:
   - Under finite resource upkeep, `full` sustains **`82.5%`** metabolically viable survival (`reserve ≥ UPKEEP`) among at-risk vortices via autonomous dissolution and reserve recycling (`53` nucleations, `47` fissions, `3` integrations, `64` dissolutions across 8 seeds), whereas `fixed_hierarchy` collapses to **`10.1%`** viable survival due to unrecycled starvation.
4. **4-Criteria Causal Individuality Transitions (`HRV-E3`) — PASS**:
   - Out of `221` sibling-coalition audits in `full`, **`3`** transitions pass all four criteria simultaneously: non-degeneracy ($d_{\mathrm{eff}} = 1.344 > 1.12$), positive MDL synergy ($\Delta L = +58.03\text{ bits}$ *after* charging `12` bits of coordinator, channel, memory, and boundary overhead), positive counterfactual coordinator-clamp gain ($\Delta Q_{\mathrm{causal}} = +0.0477$), and superior post-injury homeostasis repair ($\Delta\mathcal{M} = +0.7003$).
   - By contrast, `corr_only_fusion` accepts `40/197` pairs (`0/40` satisfy all 4 criteria), suffering severe **negative MDL synergy ($\Delta L = -156.38\text{ bits}$)**, weaker injury repair (`+0.3021`), lower persistent novelty (`2.00` vs. `3.50`), and excessive churn (`101` dissolutions).
5. **5-Criteria Inductive Receptor Growth (`HRV-E5`) — PASS on MDL & Per-Dimension Efficiency; Nuanced on Ambient Saturation**:
   - In the 4D upward message space ($\mathbb{R}^4$), 5-criteria `full` expands selectively from `1.00 → 2.00` dimensions (`92/632` proposals accepted), achieving **`+24.10 bits` positive online MDL gain**, cutting held-out prediction MSE by **`52.2%`** vs. `fixed_U` (`0.00132` vs. `0.00276`), raising downstream child-program accuracy (`0.7844` vs. `0.7567`), and delivering **`2.58×` higher prediction gain per added dimension** (`0.001656` vs. `0.000643`) than ungated baselines.
   - However, because messages live in $\mathbb{R}^4$ with `max_dim = 4`, ungated `cov_only_U` and `random_axis_U` accept every reserve-feasible step (`final_dim = 4.00`), trivially spanning all of $\mathbb{R}^4$ (`recon = 0.00000`, `pred = 0.00083`) at the cost of `3×` reserve expenditure and **negative online MDL gain** (`-10.16 bits` and `-1.12 bits`). Testing raw subspace selection beyond trivial ambient saturation will require ambient message dimension $d_{\mathrm{msg}} \gg d_{\max}$.
6. **Autonomous Error-Correcting Router Selection & Live `1 → 3 → 1` Decay (`HRV-E6`) — PASS**:
   - Trained under wire flip rate $p = 0.10$, `full` autonomously selects majority-vote (`focus → repeat → vote`) upward routers on **`3/7`** active chains vs. **`0/8`** in `no_repair_primitives` and **`0/7`** in `noise_free_training` ($p = 0$ during training), improving depth-4 bit fidelity (`0.7632` vs. `0.7041`) and depth-12 fidelity (`0.5874` vs. `0.5464`).
   - At depth `32`, single-word `1 → 3 → 1` relay fidelity decays to `0.5146` (`≈ 0.50` chance), empirically confirming `HRV-T5`'s bounded-width Markov reset theorem inside the live ecological engine.
7. **Upward Macro Transfer, Cumulative Reachability, and Meta-Rule $\mathcal{E}_v$ (`HRV-E4, E7, E8`) — MIXED / PARTIALLY NEGATIVE (Critical Structural Discovery)**:
   - **What succeeded**: Multi-depth nested macro composition (`g₁ → g₂ → g₃`, up to depth 3) genuinely emerges in `full`, unlocking `repair` and `joint` (`6/6` goals reached in `seed 2`; mean `2.62/6` vs. `2.12/6` in `flat_primitives_only`, which reaches `repair`/`joint` in `0/8` seeds) and raising newborn `joint` quality on the common prebirth bank (`0.9287` in `full` vs. `0.9062` in `flat_primitives_only` and `0.8350` in `random_macro`). Individual upward transfers in `full` decode `41/116` payloads, modify `28` parent libraries, preserve prior capabilities in `27/28` transfers, and immediately expand parent reachability in `3/28`.
   - **What failed / traded off (and exact root causes)**:
     1. **Mortality–Inheritance Trade-off (`HRV-E4` & `HRV-E7`)**: In all `8/8` seeds of `full`, the founding root `0` eventually dissolves under metabolic upkeep (`dissolve()` recycles physical `reserve` and `act` projectors to the parent/pool, **not** `grammar["macros"]` to surviving children). Consequently, upward macros accumulated inside dying ancestors are lost at root turnover: by $t = 176$, the surviving root (`owner = 6` or `7`) holds only single-lineage macros (`cross_lineage = 0/8`, `qualified = 0/24`), matching `no_upward_macro` at the terminal snapshot (`2.62/6`, `0.9287`), whereas `fixed_hierarchy`—where root `0` never dies—accumulates **`4.00/6` capabilities with `8/8` zero-regression**!
     2. **Greedy Beam=3 Alphabet Crowding (`random_macro`)**: In the small 7-primitive alphabet under greedy width-3 beam search, `random_macro`'s shuffled multi-op macros degrade newborn `joint` quality (`0.8350` vs. `0.9287` in `full`) and cause frequent regressions (`3/8` zero-regression seeds), yet accidentally diversify beam prefixes enough to hit `3.62/6` thresholded goals.
     3. **Scalar Meta-Weight Saturation (`HRV-E8`)**: Learning 3 logistic promotion weights $\theta \in \mathbb{R}^3$ (`mean_theta = [+0.116, +0.308, -0.119]`) boosts early macro promotion efficiency (`0.920` vs. `0.742` promotions per `1,000` primitive steps in `t = 32..80`), but does not outperform `fixed_meta_E` at $t = 176$ (`2.62` vs. `2.88` caps; `0.9287` vs. `0.9395` newborn `joint` quality), echoing Paper 1's `Experiment A2` lesson that low-dimensional scalar meta-weights do not substitute for structural meta-search changes.

---

## 2. Full 15-Arm Quantitative Matrix (`8` Seeds Each, `120` Verified Runs)

All values below are exact means (or counts/maxima) computed directly from `results/hrv_part2_ablations.json`:

| Arm | Max Ledger Drift | State Div | Env SD | Sync Collapse | Novelty | Viable Surv | ETI Acc/Aud | Final $U$ Dim | $U$ Pred MSE | Depth-4 Hit | Depth-32 Hit | Final Caps (`/6`) | Zero-Reg (`/8`) | Offspring Joint $Q$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `full` | `1.09e-14` | `1.0453` | `0.0137` | `0.0331` | `3.50` | `0.825` | `3/221` | `2.00` | `0.00132` | `0.7632` | `0.5146` | `2.62` | `5/8` | `0.9287` |
| `no_lateral_G` | `9.55e-15` | `1.0000` | `0.0050` | `0.0382` | `3.00` | `0.844` | `0/0` | `1.00` | `0.00276` | `0.7534` | `0.5327` | `3.62` | `6/8` | `0.9355` |
| `unregulated_sync` | `1.44e-14` | `0.4139` | `0.0151` | `0.5599` | `5.62` | `0.846` | `0/266` | `1.75` | `0.00159` | `0.8232` | `0.5391` | `3.62` | `5/8` | `0.9414` |
| `fixed_hierarchy` | `8.88e-15` | `0.9466` | `0.0149` | `0.0000` | `4.12` | `0.101` | `0/100` | `1.88` | `0.00103` | `0.7773` | `0.5327` | `4.00` | `8/8` | `0.9268` |
| `top_down_only` | `1.09e-14` | `1.0467` | `0.0136` | `0.0331` | `3.50` | `0.826` | `0/222` | `2.00` | `0.00132` | `0.7534` | `0.5132` | `2.62` | `5/8` | `0.9287` |
| `corr_only_fusion` | `1.09e-14` | `0.9862` | `0.0167` | `0.0420` | `2.00` | `0.837` | `40/197` | `2.38` | `0.00095` | `0.7388` | `0.5137` | `3.38` | `3/8` | `0.9229` |
| `no_upward_macro` | `1.18e-14` | `1.0497` | `0.0135` | `0.0357` | `3.75` | `0.830` | `2/222` | `2.00` | `0.00167` | `0.7651` | `0.5254` | `2.62` | `6/8` | `0.9287` |
| `random_macro` | `1.15e-14` | `1.0682` | `0.0135` | `0.0413` | `3.88` | `0.830` | `0/214` | `1.88` | `0.00169` | `0.8003` | `0.5479` | `3.62` | `3/8` | `0.8350` |
| `fixed_U` | `9.99e-15` | `1.0448` | `0.0145` | `0.0304` | `3.62` | `0.840` | `3/231` | `1.00` | `0.00276` | `0.7041` | `0.5020` | `3.12` | `5/8` | `0.9375` |
| `cov_only_U` | `1.04e-14` | `1.0706` | `0.0130` | `0.0419` | `4.12` | `0.826` | `2/226` | `4.00` | `0.00083` | `0.8247` | `0.5649` | `3.25` | `6/8` | `0.9355` |
| `random_axis_U` | `1.11e-14` | `1.0886` | `0.0151` | `0.0122` | `4.12` | `0.827` | `3/234` | `4.00` | `0.00083` | `0.7842` | `0.5308` | `3.00` | `5/8` | `0.9326` |
| `no_repair_primitives` | `1.07e-14` | `1.0410` | `0.0137` | `0.0376` | `3.25` | `0.834` | `3/215` | `1.75` | `0.00136` | `0.7041` | `0.5020` | `2.12` | `8/8` | `0.9062` |
| `noise_free_training` | `1.04e-14` | `1.0409` | `0.0150` | `0.0217` | `4.12` | `0.813` | `9/245` | `2.25` | `0.00132` | `0.7041` | `0.5020` | `2.25` | `6/8` | `0.9062` |
| `flat_primitives_only` | `9.99e-15` | `1.0560` | `0.0144` | `0.0271` | `3.88` | `0.837` | `2/219` | `2.12` | `0.00131` | `0.7622` | `0.5347` | `2.12` | `8/8` | `0.9062` |
| `fixed_meta_E` | `1.07e-14` | `1.0624` | `0.0137` | `0.0288` | `3.88` | `0.827` | `2/216` | `1.88` | `0.00154` | `0.7798` | `0.5420` | `2.88` | `5/8` | `0.9395` |

---

## 3. Detailed Breakdown of Part I Constructive Certificates (`hrv_part1_theorems.json`)

| Theorem | Verified Mathematical Certificate | Primary Value in `hrv_part1_theorems.json` |
|---|---|---|
| **HRV-T1** | Cayley frame determinant; nested projector rank; 5-step versioned fission/fusion/dissolve/refuse DAG | `det = 1`, `nested_rank = 4`, strictly increasing heights across `birth → fission → fusion → dissolve → refuse` |
| **HRV-T2** | Exact rational quadratic budget across all 7 structural & continuous operations | Identically `127/144` across `fluid`, `nucleate`, `fission`, `lateral`, `core_and_boundary`, `pool_and_fund`, `dissolve` |
| **HRV-T3** | Telescoping $b_j = W/[j(j+1)]$ chain + exact rational Cantor $[0,1]\times\mathbb{T}^n$ preimages | `64` vertices (`depth = 63`), `remaining_reserve = 1/65`, `8/8` distinct 2-birth rational preimages |
| **HRV-T4** | Locality lower bound $k < L$ and depth-independent return separation | `first_difference = L` and `separation = 1` at `L ∈ {1, 3, 16, 128}` |
| **HRV-T5** | Disjoint 3-MAJ threshold $p < 1/6$ vs. collapsed `1→3→1` decay vs. finite-$E_0$ multiplexed bundle | Tree $q_{1024}$: `0.0581` ($p=1/10$), `0.4714→0.5` ($p=1/6$), `0.5` ($p=1/5$); collapsed-64 = `0.4875`; $L=1000, p=0.1, \delta=10^{-3}$ certified at $w=5969$, `error_upper = 9.984e-4` under $E_0 = 2$ |
| **HRV-T6** | Logistic circulation concentration from vortex-free $\Phi(0)$ + super-vortex integration above $V_0$ | `initial_vortices = []`; `v0` born at `3.1972` (`ode_defect = 1.58e-92`), `v1` at `4.2958` (`0.0`), integrated under `super` at `5.2958` with exact `total = 9/4` |

---

## 4. Next Architectural Implications (Directly Derived from the Negative/Mixed Findings)

The three mixed/negative findings in Part II isolate the exact design upgrades required for **HRV v2** (and future multi-vortex LLM coupling):
1. **Dissolution Library Bequest (Resolving the Mortality–Inheritance Trade-off)**: When an ancestor vortex $p$ dissolves (`dissolve(p)`), bequeath its validated macro library `p["grammar"]["macros"]` to its surviving children (or an energy-paid cultural archive mode in $\Phi$) alongside its physical `reserve`, combining `fixed_hierarchy`'s `4.00/6` zero-regression accumulation with `full`'s `82.5%` metabolic viability.
2. **MDL Corpus Compression (*Stitch*-style) + Larger Compositional Alphabet**: Replace width-3 greedy beam search over 7 ops with exact MDL subtree compression over a richer operator vocabulary (`≥ 16–32` typed continuous/symbolic operators) and higher ambient message dimension ($d_{\mathrm{msg}} \ge 16 \gg d_{\max}$) so random shuffles and blind ambient saturation fail completely.
3. **Structural Meta-Rule Evolution (`HRV-E8`)**: Promote $\mathcal{E}_v$ itself from 3 scalar weights $\theta \in \mathbb{R}^3$ to a symbolic abstraction/pruning program over candidate syntax trees.
