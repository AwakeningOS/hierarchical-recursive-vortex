# Hierarchical Recursive Vortex (HRV) — Master Mathematical & Experimental Specification

> **Epistemic Status**: Pre-implementation formal specification (`2026-12-02`). None of the new HRV theorems (`HRV-T1`–`HRV-T6`) or emergent engine experiments (`HRV-E1`–`HRV-E8`) have been executed yet; inherited No-Go bounds and baseline facts come from audited Paper 1 (*Inductive Closed Vortex*, Zenodo `10.5281/zenodo.24733257`).

---

## 1. Foundational Architecture: Primordial Fluid $\Phi$ and Three-Layer Relational Universe

### 1.1 Universe Tuple $\mathcal{U}_t$
At time $t \ge 0$, the closed universe state is
$$
\mathcal{U}_t = \big(\Phi(t),\; R_{\mathrm{pool}}(t),\; \mathcal{V}_t,\; \mathcal{C}_t,\; \mathcal{L}_t,\; \mathcal{G}_t,\; \{V_v(t)\}_{v \in \mathcal{V}_t}\big),
$$
where:
1. **Primordial Fluid Field $\Phi(t) \in \mathcal{H}_\infty$**:
   - $\mathcal{H}_\infty = \varinjlim_n \mathcal{H}_n \subset \ell^2(\mathbb{N}; \mathbb{C})$ (or $\ell^2(\mathbb{N}; \mathbb{R})$) is the inductive limit of finite-dimensional active subspaces, paired with unallocated scalar reserve $R_{\mathrm{pool}}(t) \ge 0$ (or quiescent reserve coordinates as in ICV Section 4).
   - At $t = 0$, **no vortex needs to be presupposed** ($\mathcal{V}_0 = \varnothing$). All active norm resides in the background fluid $\Phi(0) = \Phi_{\mathrm{fluid}}(0)$.
   - Crucially, **the first nucleated vortex $V_0$ and the current top-level root(s) $\max(\mathcal{C}_t)$ of the containment hierarchy are strictly distinguished**: Bottom-up integration can form higher-level vortices $V_{\mathrm{sup}}$ that contain $V_0$ (`V_0 \prec_{\mathcal{C}_t} V_{\mathrm{sup}}`).
2. **Three Distinct Structural Graphs**:
   - **Containment Hierarchy $\mathcal{C}_t = (\mathcal{V}_t, \prec_{\mathcal{C}_t})$**: A finite strict partial order whose Hasse diagram is a **forest of rooted trees** (nested containment: $w \prec_{\mathcal{C}_t} v$ means vortex $w$ currently lives inside vortex $v$). Updated by Top-down fission, Bottom-up integration, and dissolution/ejection.
   - **Event-Indexed Lineage DAG $\mathcal{L}_t = (\mathcal{E}_t \cup \mathcal{V}_{\le t}, E_{\mathcal{L}_t})$**: A **bipartite time-stamped directed acyclic graph** whose event vertices $e = (\tau_e, \mathrm{type}_e, \mathrm{inputs}_e, \mathrm{outputs}_e) \in \mathcal{E}_t$ record nucleation ($\Phi \to V_0$), differentiation ($V_p \to \{V_p', V_c\}$), integration ($\{V_1,\dots,V_k\} \to V_{\mathrm{new}}$), split/expulsion, and extinction. Because vertices are time-stamped events ($\tau_{e_1} < \tau_{e_2}$ along every directed path), $\mathcal{L}_t$ **remains strictly acyclic even if vortices repeatedly fuse, split, and re-fuse**.
   - **Cross-Hierarchy Interaction Graph $\mathcal{G}_t = (\mathcal{V}_t \cup \{\mathrm{fluid}\}, E_{\mathcal{G}_t})$**: Dynamic undirected/signed coupling graph specifying which vortices currently exchange energy and signals across sibling, parent-child, or cross-branch boundaries.
3. **Homogeneous Local Vortex Tuple $V_v(t)$**:
   Every vortex $v \in \mathcal{V}_t$—regardless of whether it is $V_0$, a deep leaf, or an emergent super-vortex—shares the **identical data type and local recursive update law**:
   $$
   V_v(t) = \big(P_v^{\mathrm{core}}(t),\; P_v^{\mathrm{act}}(t),\; R_v(t),\; U_v(t),\; J_v(t),\; G_v(t),\; H_v(t)\big).
   $$

---

## 2. Non-Double-Counted Projector Calculus & Quadratic Budget Ledger (`HRV-T1`, `HRV-T2`)

### 2.1 Elementary vs. Total Projectors (Eliminating Norm Double Counting)
For each vortex $v \in \mathcal{V}_t$, define its **elementary (own) projector**
$$
P_v^{\mathrm{elem}}(t) = P_v^{\mathrm{core}}(t) + P_v^{\mathrm{act}}(t), \qquad P_v^{\mathrm{core}}(t)\,P_v^{\mathrm{act}}(t) = 0,
$$
where:
- $c_v(t) = P_v^{\mathrm{core}}(t)\Phi(t)$ is $v$'s **mutable identity core** (slowly consolidated, not permanently frozen),
- $z_v(t) = P_v^{\mathrm{act}}(t)\Phi(t)$ is $v$'s **plastic active region**,
- $R_v(t) \ge 0$ is $v$'s **local unallocated reserve**.
- For a composite vortex $u$ (having children in $\mathcal{C}_t$):
  - If $u$ is purely a coarse-grained readout of its constituents, $P_u^{\mathrm{elem}}(t) = 0$ and $R_u(t) = 0$ (**zero extra norm**).
  - If $u$ undergoes a genuine causal transition in individuality with an autonomous coordinator state, $P_u^{\mathrm{elem}}(t) \ne 0$ is an orthogonal subspace funded from constituent reserves $\sum_{i=1}^k \Delta R_{v_i}$.

Together with the background fluid projector $P_{\mathrm{fluid}}(t)$, the family $\{P_{\mathrm{fluid}}(t)\} \cup \{P_v^{\mathrm{elem}}(t)\}_{v \in \mathcal{V}_t}$ forms a **mutually orthogonal resolution of the active Hilbert space**:
$$
P_\alpha(t)^\dagger = P_\alpha(t), \qquad P_\alpha(t) P_\beta(t) = \delta_{\alpha\beta} P_\alpha(t), \qquad P_{\mathrm{fluid}}(t) + \sum_{v \in \mathcal{V}_t} P_v^{\mathrm{elem}}(t) = I_{\mathcal{H}(t)}.
$$
Meanwhile, a vortex $v$'s **nested total projector** is
$$
P_v^{\mathrm{tot}}(t) = P_v^{\mathrm{elem}}(t) + \sum_{w \prec_{\mathcal{C}_t} v} P_w^{\mathrm{elem}}(t),
$$
which automatically satisfies $(P_v^{\mathrm{tot}})^2 = P_v^{\mathrm{tot}}$ and $w \preceq_{\mathcal{C}_t} v \implies P_w^{\mathrm{tot}} P_v^{\mathrm{tot}} = P_w^{\mathrm{tot}}$.

By mutual orthogonality of $\{P_{\mathrm{fluid}}\} \cup \{P_v^{\mathrm{elem}}\}$, the global quadratic budget satisfies **exact Pythagoras conservation without double counting** and without any uniform floor $C_{\min} > 0$:
$$
E_0 = \|\Phi_{\mathrm{fluid}}(t)\|^2 + R_{\mathrm{fluid}}(t) + \sum_{v \in \mathcal{V}_t} \Big(\|c_v(t)\|^2 + \|z_v(t)\|^2 + R_v(t)\Big) = \mathrm{const}.
$$

### 2.2 Continuous Evolution of State $\Phi(t)$ and Moving Boundaries $P_v(t)$
Between discrete structural events ($\mathcal{E}_t$):
1. **Field Dynamics**:
   $$
   \dot{\Phi}(t) = \mathcal{J}\big(\Phi(t), \{P_v(t)\}, \{G_v(t)\}, \mathcal{G}_t\big)\,\Phi(t), \qquad \mathcal{J}^\dagger = -\mathcal{J},
   $$
   decomposed into internal skew-adjoint vortex generators $P_v^{\mathrm{elem}} J_v P_v^{\mathrm{elem}}$, background fluid generator $P_{\mathrm{fluid}} J_{\mathrm{fluid}} P_{\mathrm{fluid}}$, and cross-graph skew-adjoint couplings $B_{vu} = -B_{uv}^\dagger$ along edges $\{u,v\} \in E_{\mathcal{G}_t}$. This guarantees $\frac{d}{dt}\|\Phi(t)\|^2 = 0$.
2. **Moving Vortex Boundaries via Lax–Kato Isospectral Commutator Flow**:
   To satisfy $\dot{P}_v = \mathcal{B}_{G_v}(\Phi, P_v, H_v)$ **while strictly preserving $P_\alpha^\dagger = P_\alpha$, $P_\alpha^2 = P_\alpha$, and $P_\alpha P_\beta = 0$ for all $t$**, boundary motion is generated by a skew-adjoint boundary operator $K(t)^\dagger = -K(t)$ assembled from local pairwise boundary exchanges $K(t) = \sum_{\{\alpha,\beta\} \in E_{\mathcal{G}_t}} K_{\alpha\beta}(\Phi, P, H, G)$:
   $$
   \dot{P}_\alpha(t) = [K(t), P_\alpha(t)] = K(t)P_\alpha(t) - P_\alpha(t)K(t).
   $$
   - Because $P_\alpha(t) = U_K(t) P_\alpha(0) U_K(t)^\dagger$ for unitary $U_K$, idempotency, Hermiticity, rank, and pairwise orthogonality hold **identically** along smooth flows!
   - Furthermore, slow core plasticity ("変わる私") within vortex $v$ is simply an internal subspace rotation $K_v^{\mathrm{core}\leftrightarrow\mathrm{act}} = -(K_v^{\mathrm{core}\leftrightarrow\mathrm{act}})^\dagger$ acting inside $P_v^{\mathrm{elem}}$, smoothly rotating protected structure $c_v$ and plastic structure $z_v$ while preserving $\|c_v\|^2 + \|z_v\|^2$.
3. **Discrete Structural Events (Rank/Topology Transitions)**:
   - **Nucleation (`HRV-T6`)**: $\Delta P \subset P_{\mathrm{fluid}}$ with persistent coherent circulation promotes to $P_{V_0}^{\mathrm{elem}}$; fluid budget decreases by $\|\Delta P \Phi\|^2 + \Delta R_{\mathrm{fluid}}$.
   - **Top-down Fission**: Parent $p$ splits an orthogonal sub-projector $\Delta P \subset P_p^{\mathrm{act}}$ (plus reserve $\Delta R_p$) into child $c$, setting $P_p^{\mathrm{act},+} = P_p^{\mathrm{act}} - \Delta P$ and $R_p^+ = R_p - \Delta R_p$.
   - **Bottom-up Integration (`HRV-E3`)**: Coalition $\{V_1,\dots,V_k\}$ pools $\Delta R_{\mathrm{new}} = \sum_{i=1}^k \Delta R_{v_i}$ (and/or orthogonal boundary subspaces $\Delta P_{v_i}$) to instantiate $V_{\mathrm{new}}$ with $w \prec_{\mathcal{C}_{t^+}} V_{\mathrm{new}}$ for $w \in \{V_1,\dots,V_k\}$.
   - **Dissolution / Extinction**: When a vortex $v$ loses self-maintenance, $P_v^{\mathrm{elem}}$ and $R_v$ return to its immediate $\mathcal{C}_t$-parent (or to surviving coalition members upon super-vortex dissolution, or to $\Phi_{\mathrm{fluid}}, R_{\mathrm{fluid}}$ if top-level).

---

## 3. Four-Criteria Causal Individuality Transition (`HRV-E3`)

Following West et al. (2015), Krakauer et al. (2020), and Hoel et al. (2017), a candidate cluster $S = \{V_1, \dots, V_k\}$ on $\mathcal{G}_t$ promotes to a higher-level vortex $V_{\mathrm{new}}$ **if and only if** all four quantitative criteria hold over evaluation window $W$:

| # | Criterion | Mathematical Observable & Threshold | Failure Mode Blocked |
|---|---|---|---|
| 1 | **Non-Degeneracy (Division of Labor)** | Effective participation ratio $d_{\mathrm{eff}}(S) = \frac{(\operatorname{tr}\Sigma_S)^2}{\operatorname{tr}(\Sigma_S^2)} \ge d_{\min} > 1$ and pairwise subspace coherence $< 1 - \eta_{\mathrm{sync}}$ | Blocks trivial global phase synchronization / redundant clones |
| 2 | **Description-Length Synergy** | $\Delta L(S) = L_{\mathrm{separate}}(S) - L_{\mathrm{integrated}}(S \cup \{V_{\mathrm{new}}\}) > 0$, explicitly penalizing coordinator state dim, communication channels, memory, and boundary maintenance | Blocks bloated zero-benefit wrapper nodes |
| 3 | **Causal Integration (Downward/Coordinative Power)** | Counterfactual clamp intervention disabling $V_{\mathrm{new}}$'s coordinator coupling ($B_{V_{\mathrm{new}}, v_i} \leftarrow 0$ from identical snapshot): $\Delta Q_{\mathrm{causal}} = Q_{\mathrm{intact}} - Q_{\mathrm{disabled}} > \delta_{\mathrm{causal}} > 0$ | Blocks epiphenomenal / purely passive summary labels |
| 4 | **Self-Maintenance & Perturbation Repair** | Under matched exogenous/internal state perturbation $\delta\Phi$ or single-member dropout, recovery ratio $\mathcal{M}_{\mathrm{intact}} > \mathcal{M}_{\mathrm{separate}}$ | Requires genuine emergent homeostasis that individual vortices lacked |

---

## 4. Upward Return, Local Error Restoration, and Finite-Budget Information Limits (`HRV-T4`, `HRV-T5`)

### 4.1 Exact Distinction Between Three Noisy Hierarchy Regimes
As established in the design review:
1. **Top-down Broadcast + Global Leaf ML Reconstruction** (Evans, Kenyon, Peres, & Schulman, 2000):
   - Root broadcasts 1 bit down a $b$-ary tree across $\mathrm{BSC}(p)$ edges; global reconstruction at depth $L$ succeeds iff $b(1-2p)^2 > 1$ (for $b=3$: $p < \frac{1 - 1/\sqrt{3}}{2} \approx 0.2113$). **Does NOT directly apply to local bottom-up return of leaf discoveries.**
2. **Local Recursive 3-Input Majority on Independent Disjoint Trees** (von Neumann, 1956; Hajek & Weller, 1991):
   - Each stage applies 3-input majority after wire error $p$:
     $$
     r_k = p + (1-2p)q_k, \qquad q_{k+1} = 3 r_k^2 - 2 r_k^3.
     $$
   - Jacobian at $q = 1/2$ is $\frac{3}{2}(1-2p)$, giving an attractive non-trivial fixed point $q_* < 1/2$ iff
     $$
     p < \frac{1}{6} \approx 0.1667.
     $$
3. **CRITICAL SUBTLETY FOR `HRV-T5` — Correlated Errors in Bounded-Width Upward Relays vs. Multiplexed DAGs** (von Neumann, 1956; Makur, Mossel, & Polyanskiy, 2020, *IEEE Trans. Inf. Theory* `arXiv:1811.03946`):
   - **Trap**: If a *single* leaf vortex copies 1 bit onto 3 wires, passes them to a *single* parent bit via 3-MAJ, and repeats $1 \to 3 \to 1$ up $L$ levels, errors after collapse are **100% correlated across the next 3 copies**, so $q_L \to 1/2$ exponentially for *any* $p > 0$! More generally, any upward relay of **uniformly bounded width $w_k \le W_{\max} < \infty$** with time-homogeneous positive flip probability $p \ge p_{\min} > 0$ forms a finite-state ergodic Markov chain across layers and therefore satisfies $I(X_L; Y_0) \to 0$ exponentially as $L \to \infty$.
   - **What Astra Must Formulate and Prove in `HRV-T5`**:
     Characterize the **exact feasibility boundary** for upward symbolic return under finite global quadratic budget $E_0$:
     - **(a) Deterministic threshold regime**: Per-stage worst-case perturbation $\|\xi_k\| \le \sigma < D/2$ with spotlight-funded gap $D = \Theta(\sqrt{B_{\mathrm{spot}}/w})$ gives **zero-error return for arbitrary finite depth $L$** in $O(L)$ spotlight steps.
     - **(b) Stochastic constant-noise regime ($0 < p < 1/6$)**:
       - *Impossibility*: Bounded relay width $w_k \le W_{\max}$ with constant $p > 0$ cannot preserve positive mutual information as $L \to \infty$.
       - *Possibility (Finite-Depth $L$ with Logarithmic Bundle / Coalition Width)*: By von Neumann multiplexing / Makur–Mossel–Polyanskiy random/expander DAG relay of bundle width $w(L) = \Theta(\log(L/\delta))$ and sequential spotlight time-slicing (activating at most $m_{\mathrm{active}} \le B_{\mathrm{spot}} / D^2$ gates simultaneously while quiescent buffer modes hold phases on polynomial budget $w_j \propto j^{-2}$), a leaf discovery at depth $L$ reaches the top level with error $\le \delta$ using **strictly bounded instantaneous energy $\le E_0$** and explicit latency $T_{\mathrm{return}}(L, \delta)$!
     - **(c) Single-message recovery vs. Infinite-stream capacity**: Separate (i) returning *any given* deep discovery with bounded error from (ii) lossless simultaneous storage of infinitely many independent leaf bits inside a finite-precision / finite-norm root (which remains governed by ICV Proposition 3 & Kolmogorov/metric-entropy bounds unless root dimension $d_{\mathrm{root}}(t)$ grows and quiescent recall latency scales at least linearly with stored dimension).

---

## 5. Cumulative Evolution of the Universe's Generative Language (`HRV-E4`, `HRV-E5`, `HRV-E7`, `HRV-E8`)

### 5.1 Two-Layer Upward Message & 5-Criteria Receptor Growth (`HRV-E5`)
Each vortex sends upward message $m_v = (m_v^{\mathrm{continuous}}, m_v^{\mathrm{symbolic}})$.
For continuous unrepresented return $e_v = (I - U_v U_v^\top)m_v^{\mathrm{continuous}}$, receptor subspace $U_v$ expands **only when a candidate axis passes a composite score over all 5 criteria** (incorporating ICV Experiment `A1`'s lesson that raw covariance alignment alone fails):
1. **Temporal persistence** across multiple sub-windows (non-transient),
2. **Causal utility** on held-out dynamics / generation efficiency under counterfactual projection test,
3. **Excitability** under available local reserve $R_v$,
4. **Cross-child transferability** (shared positive projection across $\ge 2$ distinct child/coalition lineages rather than idiosyncratic noise of one child),
5. **Strict MDL / description-length gain** ($\Delta \mathrm{DL}_{\mathrm{axis}} > 0$ after dimension penalty).

### 5.2 Macro-Operator Distillation & Strict Monotonic Finite-Budget Reachability (`HRV-E4`, `HRV-E7`, `HRV-E8`)
- Each vortex carries a typed compositional operator DSL $G_v = (\Sigma_v, \Pi_v, \mathcal{E}_v)$:
  - $\Sigma_v$: library of primitive + distilled composite operators (covering self-maintenance, noise/error repair, communication encoding, cooperative coupling, and fission/boundary synthesis),
  - $\Pi_v$: selection/search policy over $\Sigma_v$,
  - $\mathcal{E}_v$: **meta-update rule** determining how $G_v$ compresses, promotes, and prunes candidate abstractions (`HRV-E8`).
- **Definition of Finite-Budget Reachable Useful Set $\mathcal{A}_B(G)$**:
  Fix a standardized suite of internal environmental snapshots $\{\mathcal{S}_1, \dots, \mathcal{S}_M\}$ and a strict finite search/evaluation budget $B$ (maximum primitive applications, proposal evaluations, Simulation steps, and local energy expenditure). Define
  $$
  \mathcal{A}_B(G) = \big\{ \text{capability / dynamical structure class } \kappa \;\big|\; G \text{ achieves verified threshold } Q_\kappa \ge \tau_\kappa \text{ from } \mathcal{S}_m \text{ within budget } B \big\}.
  $$
- **Cumulative Evolution Criterion (`HRV-E7`)**:
  Across epochs $t_0 < t_1 < t_2 < \dots$, verify on **common frozen snapshots** under **identical budget $B$**:
  $$
  \mathcal{A}_B(G_{t_0}) \subsetneq \mathcal{A}_B(G_{t_1}) \subsetneq \mathcal{A}_B(G_{t_2}) \cdots
  $$
  i.e.:
  1. **Non-regression (Retention)**: $\mathcal{A}_B(G_{t_k}) \subseteq \mathcal{A}_B(G_{t_{k+1}})$ (earlier capabilities—such as self-maintenance or basic repair—are NOT catastrophically forgotten when higher compositions are added), and
  2. **Strict Expansion (Reachability of Compound Capabilities)**: Multi-depth compositions $g_{**} = g_*^{(A)} \circ g_4 \circ g_*^{(B)}$ combining skills discovered in **distinct lineages** ($V_1$: homeostasis, $V_2$: error repair, $V_3$: relay coding, $V_4$: cooperation, $V_5$: fission) become reachable within budget $B$, whereas $G_{t_0}$ (initial primitives only) and `random_macro` (promoting unvalidated random compositions of equal count/arity) fail within budget $B$.

---

## 6. Complete Research Roadmap & Ablation Matrix

### Part I — Exact Mathematical Model (`HRV-T1` to `HRV-T6`)
| ID | Theorem / Mathematical Target | Exact Deliverable |
|---|---|---|
| **HRV-T1** | Shared primordial fluid $\Phi \in \mathcal{H}_\infty$, orthogonal elementary vs. total projectors, and 3-layer universe $(\mathcal{C}_t, \mathcal{L}_t, \mathcal{G}_t)$ | Well-posedness of Lax–Kato commutator boundary flow $\dot{P}_\alpha = [K, P_\alpha]$ + acyclicity of event-vertex lineage DAG $\mathcal{L}_t$ under arbitrary fission/fusion cycles |
| **HRV-T2** | Exact quadratic budget conservation across all 4 operations | Proof that $E_0 = \|\Phi_{\mathrm{fluid}}\|^2 + R_{\mathrm{fluid}} + \sum_v (\|c_v\|^2 + \|z_v\|^2 + R_v)$ is invariant under continuous flow, lateral coupling $B_{vu}=-B_{uv}^\dagger$, Top-down fission, Bottom-up ETI pooling, and dissolution |
| **HRV-T3** | Unbounded growth of vortex count $\|\mathcal{V}_t\|$, containment depth $\operatorname{depth}(\mathcal{C}_t)$, and reachable dimension | Constructive model inheriting ICV deterministic Cantor supply ($[0,1]\times\mathbb{T}^n$) and relational branching supply ($\mathbb{T}^n$) without uniform $C_{\min}>0$ cap |
| **HRV-T4** | Causal upward return from arbitrary hierarchy depth $L$ | Constructive proof that a leaf perturbation at arbitrary depth $L$ produces an $O(1)$ finite state separation at the top-level vortex / primordial core in $\ge L$ local steps |
| **HRV-T5** | Finite-budget local error correction & upward information capacity limits | Tight separation between (i) deterministic $\sigma < D/2$, (ii) single-wire / bounded-width $w=O(1)$ exponential forgetting for $p>0$, (iii) $p < 1/6$ local 3-MAJ restoration with logarithmic bundle/coalition width $w = \Theta(\log(L/\delta))$ + spotlight scheduling under finite $E_0$, and (iv) stream capacity vs. root dimension growth |
| **HRV-T6** | Genesis of first self-maintaining vortex $V_0$ from vortex-free fluid $\Phi(0)$ | Exact sufficient condition (and explicit finite-dimensional skew-symmetric nonlinear triad/quartic fluid construction) for spontaneous localization & nucleation $\mathcal{V}_0 = \varnothing \to \mathcal{V}_{t_1} = \{V_0\}$ |

### Part II — Emergent HRV Engine & Systematic Ablations (`HRV-E1` to `HRV-E8`)
All mechanisms are integrated into the flagship **Full HRV** model from the outset; each research claim is tested via **single-mechanism removal ablations** plus matched random/fixed controls across $\ge 8$ seeds:

| ID | Target Capability | Ablation / Control Removed from Full HRV | Primary Falsifiable Metric |
|---|---|---|---|
| **HRV-E1** | Internal ecological diversification via $\mathcal{G}_t$ | `no_lateral_G` ($E_{\mathcal{G}_t}$ restricted to parent-child) & `unregulated_sync` | Inter-vortex state/environment diversity, sync-collapse rate, persistent novelty |
| **HRV-E2** | Autonomous fission, fusion, dissolution, and budget recycling | `fixed_hierarchy` (static tree, no turnover) |Exact norm conservation drift ($\le 10^{-13}$), survival efficiency under resource scarcity |
| **HRV-E3** | 4-criteria causal ETI (Bottom-up super-vortex emergence) | `top_down_only` (no Bottom-up fusion) & `corr_only_fusion` (naive correlation grouping) | $\Delta L > 0$, clamp intervention $\Delta Q_{\mathrm{causal}} > 0$, post-perturbation repair gain |
| **HRV-E4** | Upward transfer of child-discovered macro-operators to parent/ancestors | `no_upward_macro` (local learning only, no symbolic return) & `random_macro` | Common-snapshot intervention gain of $G_{\mathrm{ancestor}}^+$ on newly spawned children |
| **HRV-E5** | 5-criteria inductive receptor growth $U_v$ | `fixed_U` (frozen receptor dim), `cov_only_U` (ICV `A1` baseline), `random_axis_U` | Held-out upward message reconstruction + downstream generative fitness per added dim |
| **HRV-E6** | Autonomous acquisition of error-correcting / self-repair rules | `no_repair_primitives` / noise-free evolved $G$ tested in noisy return channel ($0 < p < 1/6$) | Deep-lineage symbolic fidelity & spontaneous selection of redundant/spotlight repair motifs |
| **HRV-E7** | Multi-generational cumulative expansion $\mathcal{A}_B(G_{t+1}) \supsetneq \mathcal{A}_B(G_t)$ | `flat_primitives_only` ($G_0$ with same search budget $B$) | Strict set-inclusion rate, zero-regression check, discovery of depth-$\ge 2$ cross-lineage macros |
| **HRV-E8** | Meta-evolution of the rule-updating operator $\mathcal{E}_v$ itself | `fixed_meta_E` (static compression/promotion heuristic) | Sample/budget efficiency of macro discovery in late generations vs. early generations |
