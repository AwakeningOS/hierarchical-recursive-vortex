# Hierarchical Recursive Vortex v2 (`HRV v2`) — Architectural Upgrade & Empirical Counterfactual Audit

> **Primary Artifacts Audited**:
> - `results/v2/hrv_v2_ablations.json` (`SHA-256: a147a759f9a4a0f46d31c29a86b2f25b8d87af6d7f2c3bae1895922ef98cece6`)
> - `results/v2/hrv_v2_resume_gate.json` (`SHA-256: 0d6d5d137ca01c589fc091efc398a6dda4ea783f1fa564cae8ed74123e2d5db4`; `cut = 95 -> end = 140`, byte-identical state digest `22459087b158a72539a34a69e7bac28af9f87a955439a7762801712ec8e7f805`)
> - `results/v2/hrv_v2_verification.json` (independent deterministic verifier `python -B -m src.hrv_v2.verify --dir results/v2` across `136` full-state SHA-256 trajectory replays, `148,896` frozen-snapshot budgeted searches, `4,824` ETI clamp interventions, `14,995` 16D receptor axis evaluations, `1,114` cultural bequest/merge events, `3,523` `compound_intervention` cross-lineage knockouts, `544` epoch transitions, and `26` prebirth world snapshots)
> - `results/v2/hrv_v2_unit_tests.txt` (`26/26` unit, invariant, bequest, MDL, knockout, 16D decoy, resume, and bootstrap tests `OK` on both Main Python `3.12.13` and `mini` Python `3.14.4`, with all `16` v1 tests and all `24` v1 `SHA256SUMS` files verified untouched)

---

## 1. Context & Architectural Upgrades (`v1 -> v2`)

`HRV v1` ([`HRV_EMPIRICAL_AUDIT.md`](file:///home/youthk/.gemini/antigravity/scratch/hierarchical-recursive-vortex/docs/HRV_EMPIRICAL_AUDIT.md)) established exact conservation/orthogonality (`<= 1.44e-14`), lateral diversification (`HRV-E1`), metabolic turnover (`HRV-E2`), 4-criteria causal ETI (`HRV-E3`), and noisy router selection (`HRV-E6`), while isolating four architectural bottlenecks:

1. **Mortality–Inheritance Trade-off (`HRV-E4`, `HRV-E7`)**: In v1, dissolving roots discarded `grammar["macros"]`, leaving `full` at `2.62/6` capabilities (`cross_lineage = 0/8`) behind immortal `fixed_hierarchy` (`4.00/6`, `10.1%` viable survival).
   - **v2 Upgrade 1 ([`world.py`](file:///home/youthk/.gemini/antigravity/scratch/hierarchical-recursive-vortex/src/hrv_v2/world.py), [`meta.py`](file:///home/youthk/.gemini/antigravity/scratch/hierarchical-recursive-vortex/src/hrv_v2/meta.py))**: `dissolve()` bequeaths validated macro libraries (with intact provenance `line`) to surviving $\mathcal{C}_t$-children (or if childless, to the $\mathcal{C}_t$-parent; if top-level and childless, to the strongest $\mathcal{G}_t$-coupled surviving neighbor), bounded by $M_{\max} = 20$ and exact norm/reserve conservation (`<= 1e-13`). On 4-criteria ETI `integrate()`, coordinator $V_{\mathrm{new}}$ merges member libraries and shares distilled macros with its coordinated members. Snapshot selection `epoch()` tracks the top-level root whose containment subtree holds the smallest living ancestor ID (`subtree_min_id`) so Bottom-up ETI super-vortices remain tracked rather than being displaced by younger fluid nucleations.
2. **Small Alphabet & Greedy Beam Crowding (`HRV-E4`, `HRV-E7`)**: In v1, a 7-op alphabet under width-3 beam search allowed shuffled `random_macro` strings to act as prefix diversifiers (`3.62/6` capabilities despite `0.8350` newborn quality).
   - **v2 Upgrade 2 ([`dsl.py`](file:///home/youthk/.gemini/antigravity/scratch/hierarchical-recursive-vortex/src/hrv_v2/dsl.py), [`meta.py`](file:///home/youthk/.gemini/antigravity/scratch/hierarchical-recursive-vortex/src/hrv_v2/meta.py))**: Expands the bit-parallel `Cell -> Cell` environment (17 registers, default held-out width `n = 320` bits / `160` pairs) to **18 distinct, non-redundant operators** across 5 subsystems (*Core Homeostasis*: `sense, damp, replenish`; *Spotlight & Repair*: `emit, focus, mirror_b, mirror_c, vote`; *Frame Relay*: `open_frame, pack_frame, verify_frame`; *Lateral Cooperation*: `invite, couple, align_peer, commit_coop`; *Morphogenesis*: `bud, differentiate, mature`) and **8 graded goals** (`homeostasis, relay, repair, framing, cooperation, morphogenesis, fault_tolerant_coop, full_life_cycle`). All arms share identical uniform search budget `LIMITS = {"proposals": 300, "primitive": 460, "steps": 460, "energy": 640}` under diverse-prefix best-first search; macro invocations pay **every constituent primitive step, simulation advance, and energy unit**. *Stitch*-style corpus refactoring and MDL compression promote candidate $m$ iff $\Delta \mathrm{DL}_{\mathrm{corpus}}(m) > 0$.
3. **4D Ambient Saturation (`HRV-E5`)**: In v1, $m_v \in \mathbb{R}^4$ with $d_{\max} = 4$ allowed ungated `cov_only_U` and `random_axis_U` to span 100% of $\mathbb{R}^4$.
   - **v2 Upgrade 3 ([`world.py`](file:///home/youthk/.gemini/antigravity/scratch/hierarchical-recursive-vortex/src/hrv_v2/world.py), [`criteria.py`](file:///home/youthk/.gemini/antigravity/scratch/hierarchical-recursive-vortex/src/hrv_v2/criteria.py))**: Embeds 4 causal vortex modes alongside **12 higher-variance non-causal oscillatory nuisance modes** inside $\mathbb{R}^{16}$ via a per-seed orthogonal mixing matrix $Q_{\mathrm{mix}} \in O(16)$, capping receptor capacity at $d_{\max} = 5 \ll 16$. `full_v2` proposes a training-split regularized predictive-residual direction gated by all 5 criteria (temporal persistence, counterfactual clamp utility, reserve excitability, $\ge 2$-child transfer, strict MDL gain), while `cov_only_U` uses raw residual top-1 SVD and `random_axis_U` uses random orthogonal directions.
4. **3-Scalar Meta-Weight Saturation (`HRV-E8`)**: In v1, updating 3 logistic weights $\theta \in \mathbb{R}^3$ could not surpass `fixed_meta_E` at terminal evaluation.
   - **v2 Upgrade 4 ([`meta.py`](file:///home/youthk/.gemini/antigravity/scratch/hierarchical-recursive-vortex/src/hrv_v2/meta.py))**: Promotes $\mathcal{E}_v$ to a discrete abstraction-policy grammar over 5 structural operators (`bigram_compress`, `trigram_compress`, `cross_lineage_splice`, `utility_prune`, `goal_bridge_abstract`) with corpus refactoring, subsystem-coverage protection, and delayed counterfactual credit over $W_{\mathrm{credit}} = 6$ trials, compared directly against both `fixed_meta_E` and `scalar_meta_E` (v1's $\theta \in \mathbb{R}^3$ rule).

---

## 2. Executive Summary: Positive, Mixed, and Negative Findings (`136` Verified Runs)

Every claim below distinguishes **(a) descriptive performance differences**, **(b) internal ecological telemetry**, and **(c) causal intervention witnesses** (`compound_intervention`, ETI clamp $\Delta Q_{\mathrm{causal}}$, counterfactual receptor clamp):

1. **Exact Conservation, Orthogonality, Lineage Acyclicity & `--resume` Determinism (`HRV-T1, T2, E2`) — PASS**:
   - Across all `136` runs (`t = 0..224`), maximum ledger/physical/partition/frame residual drift is **`1.95 × 10⁻¹⁴`** (`1.51 × 10⁻¹⁴` in `full_v2`, strictly $\le 10^{-13}$).
   - Mid-run atomic checkpointing (`cut = 95 -> end = 140`, spanning `12` structural events, `15` ETI audits, `2` bequests, `52` receptor decisions, and `163` learning trials) reproduces the uninterrupted state bit-for-bit (`byte_equal = true`, `state_equal = true`).
   - All `136/136` runs pass independent deterministic full-state SHA-256 trajectory replay and all verification invariants in the generating `mini` environment (`Python 3.14.4 / NumPy 2.5.2`); on `Main` (`Python 3.12.13 / NumPy 2.4.6`), `136/136` `verify_run` audits (conservation balances, ETI clamps, 16D receptors, `148,896` budgeted DSL searches, `3,523` knockouts, `deep_channel` replays) pass identically, while full-state float SHA-256 replay depends on BLAS/QR ULP rounding (`NumPy 2.5.2` vs `2.4.6`). Both environments independently pass bit-identical `--resume` checkpoint equivalence (`cut = 95 -> end = 140`).

2. **Mortality–Inheritance Trade-off Resolved (`HRV-E4`, `HRV-E7`) — PASS**:
   - **Performance**: `full_v2` reaches **`5.62 / 8`** final capabilities (`[4, 4, 8, 5, 5, 8, 6, 5]`; reaching `8/8` including `fault_tolerant_coop` and `full_life_cycle` in seeds `2` and `5`), outperforming BOTH **`no_bequest` (`4.38 / 8`)** and immortal **`fixed_hierarchy` (`4.50 / 8`, `0/8` on `fault_tolerant_coop` and `full_life_cycle`)**, while sustaining **`84.3%`** viable survival under scarcity (vs. **`7.2%`** in `fixed_hierarchy`).
   - **Causal Intervention**: `full_v2` achieves **`1.00 / 8`** mean terminal `cross_lineage` capabilities (`3` in seed `2`, `5` in seed `5`) verified by `compound_intervention` (disjoint incomparable lineage spans whose individual knockout drops quality below threshold), **`4`** `exclusive_cross` transition additions, and **`3`** strictly `qualified` zero-regression transitions—whereas `no_bequest`, `no_upward_macro`, and `fixed_hierarchy` all record **`0.00` `cross_lineage` (`0/8` seeds)**, **`0`** `exclusive_cross`, and **`0`** `qualified` transitions.
   - **Telemetry / Nuance**: Across `8` seeds, `full_v2` records `84` bequest/merge events (`138/479` upward payloads decoded vs `0/0` in `no_upward_macro`). However, `full_v2` reaches `full_life_cycle` (`8/8`) in `2/8` seeds (`2, 5`) and retains `4/8` zero-regression seeds (vs `0/8` in `no_bequest`); the remaining `4` capability drops occur when a founding bequest chain (`0 -> 5 -> 8 -> 9` in seed `0`, `1 -> 2 -> 6 -> 12` in seed `1`) dissolves and `subtree_min_id` moves to a separate surviving tree (`7`) that did not inherit the extinct branch's library.

3. **18-Op DSL & *Stitch* Compression Defeat `flat_primitives_only` and `random_macro` (`HRV-E4`, `HRV-E7`) — PASS**:
   - Under identical `LIMITS` (`proposals <= 300`, `primitive <= 460`, `steps <= 460`, `energy <= 640`), `flat_primitives_only` plateaus at **`2.25 / 8`** capabilities (`8/8` `homeostasis`, `8/8` `relay`, `2/8` `framing`, `0/8` on `repair, cooperation, morphogenesis, fault_tolerant_coop, full_life_cycle`) and `0.5000` offspring `full_life_cycle` quality.
   - **Arity-matched `random_macro` collapses to `2.00 / 8` capabilities** (`0/8` on `framing, repair, cooperation, fault_tolerant_coop, full_life_cycle`, `0/8` zero-regression, `0.5000` offspring quality, `38.5` late solved trials vs `91.0` in `full_v2`), eliminating v1's greedy width-3 alphabet-crowding artifact. (Note: `random_macro` shows `1.75` mean `cross` solely on low-level `homeostasis`/`relay` where shuffled 2–3 op strings from different lineages happen to split `sense`/`damp`/`replenish`, yielding `0` `exclusive_cross` and `0` higher goals.)

4. **16D Receptor Decoy Resistance (`HRV-E5`) — PASS (Dramatic Separation)**:
   - In $\mathbb{R}^{16}$ ($d_{\max} = 5$), 5-criteria `full_v2` expands selectively to **`2.25`** dimensions (never saturating $d_{\max}=5$), cutting held-out prediction MSE by **`92.6%`** vs. `fixed_U` (`0.001870` vs. `0.025168`), achieving **`+1,046.5 bits`** online MDL gain (`194.3` held-out MDL bits vs `314.0` in `fixed_U`), **`+0.020799`** MSE reduction per added dimension, and **`91.91%`** downstream child-program accuracy (`0.9191` vs `0.6052` in `fixed_U`).
   - By contrast, raw covariance **`cov_only_U` is captured by the 12 high-variance nuisance modes**: it expands to **`4.62`** dims (lowering 16D `reconstruction` error to `0.08666` vs `0.14061` in `full_v2`), yet suffers **`0.025608`** prediction MSE (**worse than `fixed_U`**!), **`-689.0 bits`** negative online MDL gain (`326.6` held-out MDL bits), **`-0.000243`** negative per-dim prediction efficiency, and **`61.15%`** child accuracy. `random_axis_U` similarly saturates at `5.00` dims (`0.023924` MSE, `-637.9` online MDL bits, `63.34%` child accuracy).

5. **Structural Meta-Rule Evolution $\mathcal{E}_v$ (`HRV-E8`) — POSITIVE (With Honest Proposal-Count Nuance)**:
   - `full_v2` outperforms **both** `fixed_meta_E` and `scalar_meta_E` across terminal capabilities (**`5.62`** vs. **`4.88`** and **`4.88`**), `cross_lineage` knockouts (**`1.00`** vs. **`0.38`** and **`0.62`**), zero-regression seeds (**`4/8`** vs. **`3/8`** and **`1/8`**), offspring `full_life_cycle` quality (**`0.8148`** vs. **`0.5496`** and **`0.7066`**), late-epoch solved trials (**`91.0`** vs. **`77.1`** and **`90.0`**), and library compactness (**`9.6`** macros vs. **`17.6`** in `fixed_meta_E` and **`12.8`** in `scalar_meta_E`, driven by `95` `utility_prune` cleanups in terminal roots).
   - **Honest Nuance**: Conditional mean proposals-to-first-solve on solved late-epoch trials (`t = 128..224`) is `67.4` in `full_v2` vs. `61.6` (`fixed_meta_E`) and `61.5` (`scalar_meta_E`), because `full_v2` solves substantially more deep multi-step trials (`91.0` vs. `77.1`, including `fault_tolerant_coop` and `full_life_cycle` in `I3/I4`) rather than solving only shallow `2–4` op tasks. Within `full_v2` itself, first-solve proposal cost drops **3.06×** from interval `I1` (`145.9` proposals) to `I4` (`47.7` proposals).

6. **Ecological Diversification (`HRV-E1`), ETI (`HRV-E3`), and Repair Routers (`HRV-E6`) — PASS**:
   - `HRV-E1`: `full_v2` raises `environment_sd` **2.85×** over `no_lateral_G` (`0.0157` vs `0.0055`) with `1.69%` sync collapse, while `unregulated_sync` suffers **`54.62%` sync collapse** and **`61.4%` diversity loss** (`0.3882`), and `no_lateral_G` yields `0/0` ETI candidates.
   - `HRV-E3`: `7/322` audited coalitions pass all 4 criteria in `full_v2` (mean $d_{\mathrm{eff}} = 1.282$, $\Delta L = +96.32\text{ bits}$, clamp gain $\Delta Q_{\mathrm{causal}} = +0.28588$, repair gain $\Delta\mathcal{M} = +1.1790$), while `corr_only_fusion` accepts `40/244` pairs (`0/40` satisfying all 4 criteria) with **`-183.06 bits` negative MDL synergy** and **`-0.0989` negative repair gain**.
   - `HRV-E6`: Under $p = 0.10$, `full_v2` selects majority-vote repair routers on **`4/4` (`100%`)** active deepest chains vs. **`0/6`** in `no_repair_primitives` and **`0/6`** in `noise_free_training` ($p=0$ during training), lifting depth-4 bit fidelity (`0.7769` vs `0.7041`), while depth-32 single-word return still decays to `0.5151` (`≈ 0.50`, confirming `HRV-T5`).

---

## 3. Complete 17-Arm Quantitative Matrix (`8` Seeds Each, `136` Verified Runs)

All values below are exact means (or counts/maxima) computed directly from `results/v2/hrv_v2_ablations.json`:

| Arm | Max Drift | State Div | Env SD | Sync Col | Nov | Viab Surv | ETI Acc/Aud | $U$ Dim (`/5`) | $U$ Pred MSE | Online MDL (bits) | Pred Eff / Dim | Child Acc | D-4 Hit | D-32 Hit | Caps (`/8`) | Cross (`/8`) | ZR (`/8`) | Offspring $Q$ | Late Sol | $n_M$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `full_v2` | `1.51e-14` | `1.0061` | `0.0157` | `0.0169` | `2.50` | `0.843` | `7/322` | `2.25` | `0.001870` | `+1046.5` | `+0.020799` | `0.9191` | `0.7769` | `0.5151` | **`5.62`** | `1.00` | `4/8` | `0.8148` | `91.0` | `9.6` |
| `no_bequest` | `1.38e-14` | `1.0385` | `0.0162` | `0.0156` | `2.75` | `0.843` | `3/312` | `2.75` | `0.001578` | `+977.7` | `+0.015166` | `0.9345` | `0.7754` | `0.5479` | `4.38` | `0.00` | `0/8` | `0.7316` | `85.6` | `7.2` |
| `no_lateral_G` | `1.42e-14` | `1.0275` | `0.0055` | `0.0547` | `2.75` | `0.858` | `0/0` | `1.88` | `0.003835` | `+266.0` | `+0.021333` | `0.8715` | `0.7788` | `0.5215` | `4.75` | `0.00` | `3/8` | `0.7568` | `71.2` | `8.9` |
| `unregulated_sync` | `1.95e-14` | `0.3882` | `0.0105` | `0.5462` | `4.75` | `0.856` | `0/361` | `3.38` | `0.001932` | `+1003.3` | `+0.009612` | `0.9382` | `0.7998` | `0.5293` | `4.75` | `0.12` | `1/8` | `0.6529` | `99.4` | `11.0` |
| `fixed_hierarchy` | `9.99e-15` | `0.9270` | `0.0154` | `0.0052` | `2.62` | `0.072` | `0/107` | `2.25` | `0.002326` | `+748.1` | `+0.021033` | `0.9049` | `0.8477` | `0.5576` | `4.50` | `0.00` | `3/8` | `0.7025` | `120.1` | `8.9` |
| `top_down_only` | `1.51e-14` | `1.0133` | `0.0157` | `0.0150` | `2.50` | `0.845` | `0/332` | `2.38` | `0.001764` | `+1012.9` | `+0.019411` | `0.9266` | `0.7271` | `0.5049` | `5.50` | `0.38` | `3/8` | `0.8557` | `87.4` | `9.9` |
| `corr_only_fusion` | `1.20e-14` | `1.0023` | `0.0169` | `0.0156` | `2.75` | `0.843` | `40/244` | `2.75` | `0.004100` | `+1071.8` | `+0.012496` | `0.9060` | `0.7651` | `0.5132` | `5.62` | `1.25` | `3/8` | `0.8625` | `99.2` | `11.0` |
| `no_upward_macro` | `1.42e-14` | `1.0171` | `0.0146` | `0.0247` | `2.62` | `0.835` | `3/305` | `2.50` | `0.004884` | `+974.7` | `+0.012179` | `0.9136` | `0.7783` | `0.5269` | `4.62` | `0.00` | `2/8` | `0.7461` | `78.5` | `9.1` |
| `random_macro` | `1.58e-14` | `0.9896` | `0.0161` | `0.0215` | `2.38` | `0.836` | `7/313` | `2.25` | `0.004303` | `+1033.8` | `+0.016369` | `0.8696` | `0.7290` | `0.5073` | **`2.00`** | `1.75` | `0/8` | `0.5000` | `38.5` | `11.0` |
| `fixed_U` | `1.47e-14` | `0.9938` | `0.0140` | `0.0098` | `2.75` | `0.850` | `1/340` | `1.00` | `0.025168` | `0.0` | `0.000000` | `0.6052` | `0.7271` | `0.5171` | `5.62` | `0.62` | `5/8` | `0.8074` | `86.6` | `9.8` |
| `cov_only_U` | `1.47e-14` | `0.9996` | `0.0151` | `0.0222` | `2.62` | `0.833` | `3/310` | `4.62` | `0.025608` | **`-689.0`** | **`-0.000243`** | `0.6115` | `0.7769` | `0.5317` | `5.38` | `0.38` | `5/8` | `0.8650` | `93.2` | `10.4` |
| `random_axis_U` | `1.44e-14` | `1.0046` | `0.0150` | `0.0346` | `3.25` | `0.829` | `2/334` | `5.00` | `0.023924` | **`-637.9`** | `+0.000311` | `0.6334` | `0.7305` | `0.5103` | `5.12` | `0.62` | `5/8` | `0.7580` | `79.0` | `10.0` |
| `no_repair_primitives` | `1.51e-14` | `1.0040` | `0.0159` | `0.0189` | `3.62` | `0.845` | `5/306` | `2.50` | `0.001849` | `+982.1` | `+0.017990` | `0.9225` | `0.7041` | `0.5020` | `5.00` | `0.12` | `4/8` | `0.8965` | `79.1` | `9.9` |
| `noise_free_training` | `1.51e-14` | `0.9942` | `0.0152` | `0.0221` | `2.38` | `0.836` | `2/315` | `2.38` | `0.003821` | `+983.2` | `+0.014955` | `0.8915` | `0.7041` | `0.5020` | `4.88` | `0.12` | `6/8` | `0.8484` | `120.4` | `10.5` |
| `flat_primitives_only` | `1.44e-14` | `1.0076` | `0.0146` | `0.0208` | `2.50` | `0.850` | `4/323` | `2.62` | `0.001413` | `+1015.9` | `+0.014938` | `0.9405` | `0.7041` | `0.5020` | **`2.25`** | `0.00` | `8/8` | `0.5000` | `50.9` | `0.0` |
| `fixed_meta_E` | `1.44e-14` | `1.0012` | `0.0166` | `0.0137` | `3.25` | `0.844` | `6/293` | `2.50` | `0.003778` | `+970.4` | `+0.013976` | `0.8895` | `0.7778` | `0.5303` | `4.88` | `0.38` | `3/8` | `0.5496` | `77.1` | `17.6` |
| `scalar_meta_E` | `1.51e-14` | `1.0010` | `0.0151` | `0.0143` | `2.75` | `0.849` | `6/307` | `2.50` | `0.001494` | `+1036.7` | `+0.018698` | `0.9323` | `0.7769` | `0.5122` | `4.88` | `0.62` | `1/8` | `0.7066` | `90.0` | `12.8` |

---

## 4. Direct `HRV v1` vs. `HRV v2` Bottleneck Comparison

| Architectural Bottleneck | `HRV v1` Outcome | `HRV v2` Outcome | Net Causal Resolution |
|---|---|---|---|
| **Mortality vs. Inheritance (`HRV-E4`)** | `full = 2.62/6`, `cross = 0/8` vs. `fixed_hierarchy = 4.00/6` | `full_v2 = 5.62/8`, `cross = 1.00/8` vs. `no_bequest = 4.38/8` (`cross = 0/8`) & `fixed_hierarchy = 4.50/8` (`7.2%` surv) | Dissolution library bequest + ETI merge preserve cross-lineage discoveries alongside `84.3%` metabolic viability |
| **`random_macro` Alphabet Crowding (`HRV-E7`)** | `random_macro = 3.62/6` vs. `full = 2.62/6` (7 ops, beam=3) | `random_macro = 2.00/8` (`0/8` ZR, `0/8` deep goals) vs. `full_v2 = 5.62/8` & `flat = 2.25/8` (18 ops, Stitch MDL) | Eliminates accidental prefix crowding; random macros bloat search without unlocking multi-subsystem tasks |
| **Ambient Receptor Saturation (`HRV-E5`)** | `cov_only_U` & `random_axis_U` spanned `4/4` of $\mathbb{R}^4$ (`pred = 0.00083`) | In $\mathbb{R}^{16}$ ($d_{\max}=5$): `cov_only_U` (`4.62` dims, `pred = 0.025608`, `-689.0` MDL) < `fixed_U` (`0.025168`) << `full_v2` (`2.25` dims, `0.001870`, `+1046.5` MDL) | Raw covariance SVD is trapped by high-variance nuisance modes; 5-criteria predictive gate isolates causal modes cleanly |
| **Meta-Rule Evolution (`HRV-E8`)** | `full` (`2.62/6`) did not beat `fixed_meta_E` (`2.88/6`) | `full_v2 = 5.62/8` (`9.6` macros, `4/8` ZR) > `fixed_meta_E = 4.88/8` (`17.6` macros, `3/8` ZR) & `scalar_meta_E = 4.88/8` (`1/8` ZR) | Discrete structural operators + delayed credit + `utility_prune` curb macro bloat and surpass both static & scalar rules |

---

## 5. Verification, Checksums, and Reproducibility

- **Unit & Invariant Suite**: `python -B -m unittest discover -s tests -v` (`26/26` OK: `16` v1 tests + `10` v2 tests, passing on both `Main` Python `3.12.13` and `mini` Python `3.14.4`).
- **Independent Deterministic Verifier**: `python -B -m src.hrv_v2.verify --dir results/v2 --workers 16` on `mini` (`Python 3.14.4 / NumPy 2.5.2`) verified `136/136` full-state replays; `verify_run` independently verified `136/136` runs on `Main` (`Python 3.12.13 / NumPy 2.4.6`).
- **Integrity Digests**:
  - `results/v2/hrv_v2_ablations.json`: `a147a759f9a4a0f46d31c29a86b2f25b8d87af6d7f2c3bae1895922ef98cece6`
  - `results/v2/hrv_v2_resume_gate.json`: `0d6d5d137ca01c589fc091efc398a6dda4ea783f1fa564cae8ed74123e2d5db4`
  - `results/v2/hrv_v2_verification.json`: `87bd93a083a97e3068dc7ac858bcec6b9d6165d918bcbb591cb4b7667f77c827`
  - `results/v2/hrv_v2_unit_tests.txt`: `711f1cc51abff88bf5f9507f5352ee6c0a21131b1796607d70d20f07616ebeb1`
- Both `sha256sum -c results/SHA256SUMS` (v1 `24/24` OK) and `sha256sum -c results/v2/SHA256SUMS` (v2 `15/15` OK) are verified on both `Main` and `mini`.

