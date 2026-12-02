# HRV Primary Literature Survey & Novelty Matrix

> **Purpose**: Verified mapping between each mathematical component of Hierarchical Recursive Vortex (HRV) and established prior work, separating **what is already proved in the literature** from **what HRV newly integrates and must prove/test**.

---

## 1. Domain-by-Domain Primary Sources

### A. Hierarchical Turbulence, Dual Cascades, and Vortex Condensation (`HRV-T1`, `HRV-T6`)
1. **Onsager, L. (1949)**. "Statistical hydrodynamics." *Il Nuovo Cimento*, 6(Suppl 2), 279–287.
   - **Established**: In conservative 2D inviscid flows (conserved energy + enstrophy), negative-temperature high-energy regimes spontaneously condense dispersed vorticity into large coherent vortices.
2. **Katz, N. H., & Pavlović, N. (2005)** / **Barbato, D., Morandin, F., & Romito, M. (2011)** / **Biferale, L. (2003)** (*Dyadic / Tree Shell Models of Turbulence*).
   - **Established**: Tree-structured shell models capture hierarchical energy transfer across dyadic scales $2^n$ on a fixed binary tree.
   - **Limitation**: Tree topology and coupling laws are **fixed externally**; shells do not rewrite their own generation rules, nucleate new branches endogenously, or perform Bottom-up individuality transitions.
3. **Tuteri, F., Chibbaro, S., & Alexakis, A. (2026)**. "Multi-branch Shell Models of Two-Dimensional Turbulence Exhibit Dual Energy-Enstrophy Cascades." `arXiv:2603.11892`.
   - **Established**: Multi-branch hierarchical shell geometry simultaneously sustains a **forward enstrophy cascade** (large $\to$ small scales) and an **inverse energy cascade** (small $\to$ large scales) matching 2D Navier–Stokes thermal spectra.
   - **Relation to HRV**: Provides physical motivation and concrete quadratic-invariant triad templates for bidirectional (downward + upward) cross-scale dynamics in $\Phi(t)$, though without symbolic rule distillation or self-modifying hierarchy $\mathcal{C}_t$.

### B. Co-Evolving Networks & State-Dependent Open-Ended Dynamics (`HRV-T1`, `HRV-E1`, `HRV-E8`)
4. **Berner, R., Gross, T., Kuehn, C., Kurths, J., & Yanchuk, S. (2023)**. "Adaptive dynamical networks." *Physics Reports*, 1031, 1–59.
   - **Established**: Co-evolution of node states $\dot{x}_v$ and coupling weights $\dot{B}_{vu}$ creates rich internal regimes (clustering, desynchronization, chimera states, hierarchical modularity).
   - **Relation to HRV**: Directly informs $\mathcal{G}_t$'s state-dependent coupling AND warns of global synchronization collapse as a primary falsification check (`HRV-E1`).
5. **Stepney, S. (2012)** & **Banzhaf, W., Baumgaertner, B., Beslon, G., et al. (2016)**. "Defining and simulating open-ended novelty: requirements, guidelines, and challenges." *Theory in Biosciences*, 135, 131–161.
   - **Established**: Distinguishes Level-0 variation (within fixed state space), Level-1 innovation (changing the state space / dimensionality), and Level-2 emergence (changing the meta-rules / evolutionary operators).
6. **Adams, A., Zenil, H., Davies, P. C. W., & Walker, S. I. (2017)**. "Formal Definitions of Unbounded Evolution and Innovation by State-Dependent Dynamical Law." *Scientific Reports*, 7, 997.
   - **Established**: Formalizes state-dependent rule updates $G_{t+1} = \mathcal{E}(G_t, X_t)$ in finite discrete cellular automata coupled to an environment, showing open-ended trajectories require breaking fixed-rule Poincaré recurrence (consistent with ICV Proposition 2).
   - **Limitation**: Relies on an **external bath/environment** rather than an isolated norm-conserving closed universe with rigorous reachable-dimension and finite-budget reachability proofs.

### C. Compositional Library Learning & Reusable Subroutines (`HRV-E4`, `HRV-E7`)
7. **Koza, J. R. (1993 / 1994)**. *Genetic Programming II: Automatic Discovery of Reusable Programs* (Automatically Defined Functions, ADFs). MIT Press.
8. **Ellis, K., Wong, L., Nye, M., Sablé-Meyer, M., Cary, L., Morales, L., Hewitt, L., Solar-Lezama, A., & Tenenbaum, J. B. (2021 / 2023)**. "DreamCoder: Growing generalizable, interpretable knowledge with wake-sleep Bayesian program learning." *PLDI 2021* / *Philos. Trans. R. Soc. A*, 381(2251), `PMID: 37271169`.
9. **Bowers, M., Olausson, T. X., Wong, L., Grand, G., Tenenbaum, J. B., Ellis, K., & Solar-Lezama, A. (2023)**. "Top-Down Synthesis for Library Learning (*Stitch*)." *POPL 2023*, `arXiv:2211.16605`.
   - **Established**: Compressing recurring subtrees across solved programs into reusable primitives $G^+ = G \cup \{g_*\}$ reshapes the finite-budget search prior so deeper compositions $g_{**}$ become tractable; *Stitch* performs MDL-guided top-down abstraction orders of magnitude faster than deductive refactoring.
   - **HRV's Leap**: In DreamCoder/Stitch, an **external human-curated task bank** drives wake-sleep search. In HRV, **tasks are endogenous survival, repair, communication, and coalition challenges generated inside the closed multi-vortex ecology**, and distilled macros propagate up $\mathcal{C}_t$ to reshape future vortex genesis (`HRV-E4`, `HRV-E7`).

### D. Evolutionary & Causal Individuality Transitions (`HRV-E3`)
10. **Maynard Smith, J., & Szathmáry, E. (1995)**. *The Major Transitions in Evolution*. Oxford University Press.
11. **West, S. A., Fisher, R. M., Gardner, A., & Kiers, E. T. (2015)**. "Major evolutionary transitions in individuality." *PNAS*, 112(33), 10112–10119, `PMID: 25964342`.
12. **Krakauer, D., Bertschinger, N., Olbrich, E., Flack, J. C., & Ay, N. (2020)**. "The information theory of individuality." *Theory in Biosciences*, 139, 209–223.
13. **Hoel, E. P., Albantakis, L., & Tononi, G. (2013)** / **Hoel, E. P. (2017)**. "When the map is better than the territory." *Entropy*, 19(5), 188.
    - **Established**: Biological criteria (cooperation, division of labor, conflict suppression, mutual dependence) and information-theoretic / interventional measures of temporal autonomy and macroscopic causal power.
    - **HRV's Leap**: Translates ETI into an **exact norm-conserving projector transition** $\{V_1,\dots,V_k\} \to V_{\mathrm{new}}$ inside $(\mathcal{C}_t, \mathcal{L}_t, \mathcal{G}_t)$, audited simultaneously by non-degeneracy, MDL synergy $\Delta L > 0$, clamp intervention $\Delta Q_{\mathrm{causal}} > 0$, and perturbation self-repair.

### E. Reliable Information Flow on Trees and Noisy DAGs (`HRV-T5`, `HRV-E6`)
14. **von Neumann, J. (1956)**. "Probabilistic logics and the synthesis of reliable organisms from unreliable components." *Automata Studies*, 43–98.
15. **Hajek, B., & Weller, T. (1991)**. "On the maximum tolerable noise for reliable computation by formulas." *IEEE Trans. Inf. Theory*, 37(2), 388–391.
    - **Established**: For 3-input majority formulas, $\epsilon < 1/6 \approx 0.1667$ is the exact tight threshold for bounded-error recursive restoration when gate inputs come from **disjoint subtrees** (conditionally independent errors).
16. **Evans, W., & Schulman, L. J. (1999 / 2003)**. "Signal propagation and noisy circuits" (*IEEE Trans. Inf. Theory*, 45(7), 2367–2373) & "On the maximum tolerable noise for reliable computation by formulas."
17. **Evans, W., Kenyon, C., Peres, Y., & Schulman, L. J. (2000)**. "Broadcasting on trees and the Ising model." *Annals of Applied Probability*, 10(2), 410–433.
    - **Established**: Root-to-leaves broadcasting on a $b$-ary tree preserves positive mutual information as depth $L \to \infty$ iff $b(1-2p)^2 > 1$ ($p < \frac{1 - 1/\sqrt{3}}{2} \approx 0.2113$ for $b=3$) under global leaf reconstruction.
18. **Makur, A., Mossel, E., & Polyanskiy, Y. (2020)**. "Broadcasting on Random Directed Acyclic Graphs." *IEEE Trans. Inf. Theory*, 66(2), 780–812 (`arXiv:1811.03946`, `bdag_random.pdf`).
    - **Established**: On layered DAGs with 3-majority processing, survival of a single source bit across arbitrarily many layers requires **both** $p < 1/6$ **and** layer width growing at least logarithmically ($w_k = \Omega(\log k)$); bounded width $w_k = O(1)$ loses the bit exponentially due to Markov mixing / shared-ancestor correlation!
    - **HRV's Leap (`HRV-T5`)**: Couples noisy upward DAG/bundle restoration directly to **finite quadratic energy conservation $E_0$** via mobile spotlight activation + polynomial quiescent memory $w_j \propto j^{-2}$, proving exact possibility and impossibility boundaries for upward return in a closed energy-conserving hierarchy.

### F. Self-Configuring / Self-Processing Universe Proposals (Conceptual Context)
19. **Langan, C. M. (2002)**. "The Cognitive-Theoretic Model of the Universe: A New Kind of Reality Theory." *Progress in Complexity, Information, and Design*.
    - **Relation to HRV**: Proposes a verbal/meta-logical concept of a self-configuring, self-processing language (SCSPL) without external substrate, **but provides neither a Hilbert/dynamical state-space formalization, nor No-Go theorems, nor conserved-budget dynamical equations, nor falsifiable computational experiments**. HRV turns the question *"how far can a closed system recursively generate sub-agents, hierarchies, and its own generative language?"* into an exact, theorem-backed, empirically falsifiable mathematical & computational research program.

---

## 2. Summary of HRV's Genuine Integration Novelty
While individual building blocks exist across turbulence theory, adaptive networks, library learning, evolutionary biology, and noisy circuit theory, **no prior formal model** unifies:
1. **Vortex nucleation from a shared conserved field $\Phi \in \mathcal{H}_\infty$** via rank-changing & Lax–Kato orthogonal projectors without norm double counting,
2. **Bidirectional hierarchy genesis** (Top-down fission + Bottom-up 4-criteria causal ETI + Lateral cross-hierarchy graph $\mathcal{G}_t$) tracked on separated $(\mathcal{C}_t, \mathcal{L}_t, \mathcal{G}_t)$,
3. **Finite-budget upward error-corrected return** respecting the $p < 1/6$ and DAG width/correlation bounds, and
4. **Endogenous cumulative generative-language evolution** $\mathcal{A}_B(G_{t+1}) \supsetneq \mathcal{A}_B(G_t)$ driven purely by experiences inside a closed universe.
