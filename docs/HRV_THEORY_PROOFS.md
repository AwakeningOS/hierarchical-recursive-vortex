# Hierarchical Recursive Vortex | Mathematical model and proofs

The six results below concern finite stages of a hybrid dynamical system. T1–T2 are invariants for a class of systems. T3, T4 and T6 give constructions in that class. T5 gives bounds for specified communication and memory models. The ecological experiment has its own transition laws and finite horizon. Its evidence is in [the empirical audit](HRV_EMPIRICAL_AUDIT.md).

## T1. Moving elementary subspaces, nested containment and lineage

Take a finite-dimensional real or complex Hilbert space at each stage, included isometrically into the next stage when fresh modes are needed. A state comprises a physical field \(\Phi\), nonnegative reserves, a partition of the identity into fluid and vortex core/active orthoprojectors, a containment forest, and a separate coupling graph. Write \(D(v)\) for the subtree containing \(v\) and all its descendants. With \(A_v=P_v^{\rm core}+P_v^{\rm act}\), the containment projector is \(N_v=\sum_{u\in D(v)}A_u\). Multiplying sums gives
\[
 N_uN_v=\sum_{a\in D(u)\cap D(v)}A_a.
\]
Thus \(N_v^2=N_v=N_v^\dagger\). For descendants \(N_uN_v=N_u\). Disjoint branches have orthogonal totals. A passive coordinator can have \(A_v=0\), even when \(N_v\ne0\).

Assume locally Lipschitz coefficients in the continuous state on each stage, locally bounded in time, with prescribed histories or a well-posed finite memory update. For simplicity continuous time dependence suffices. Use a common skew-adjoint \(K\) for the whole partition and a skew-adjoint \(J\) for the field. Solve the coupled equations \(\dot U=KU,\ U(0)=I,\ \dot\Phi=J\Phi\), evaluating the coefficients on \(P_\alpha=UP_\alpha(0)U^\dagger\). The finite-dimensional local existence and uniqueness theorem applies. Since \((U^\dagger U)'=0\), the solution stays unitary. Differentiation gives \(\dot P_\alpha=[K,P_\alpha]\). Conjugation preserves rank, products, adjoints and the identity. Internal core/active rotation commutes with their sum and conserves their combined projected norm when the field is held fixed. Bounded auxiliary dynamics and coefficients on finite time intervals give continuation there. Specifying an unambiguous event rule and finitely many events on every bounded interval glues the stages. An infinite cascade accumulating at a finite time would require an additional continuation law.

For a frozen \(K\), \(C_h=(I-hK/2)^{-1}(I+hK/2)\) is unitary since the two factors commute and are adjoints of each other before inversion. Its derivative at zero is \(K\). Products of such steps give a structure-preserving split update. A common frame is essential when motion mixes formerly disjoint blocks.

Give every persistent vortex a new **version** when an event changes it. Number events \(e=1,2,\ldots\) in lexicographic order of physical time and within-tick event order. Draw edges from the consumed versions to \(e\), and from \(e\) to fresh versions of the survivors and newborns. Include a fluid version when fluid participates. The integer height of an event is \(2e-1\) and that of a version produced there is \(2e\). Every edge strictly increases height. This proves acyclicity for arbitrary repetitions of fission and fusion. Timestamping only the event while reusing one unversioned vertex for its input and output would already create a 2-cycle. For containment, fission adds a child, integration inserts a parent above an antichain of siblings, and dissolution splices the children into the former parent. Each operation preserves a forest. Signed interactions may form cycles independently of both structures.

## T2. Global quadratic ledger

Let \(R_f\) be the unallocated pool. Pythagoras gives
\[
 E=\|P_f\Phi\|^2+R_f+\sum_v\big(\|P_v^{\rm core}\Phi\|^2+
       \|P_v^{\rm act}\Phi\|^2+R_v\big)=\|\Phi\|^2+R_f+\sum_vR_v.
\]
Summing nested projectors instead would charge a nonzero descendant once per ancestor. Along a continuous segment \(d\|\Phi\|^2/dt=2\Re\langle\Phi,J\Phi\rangle=0\). A block coupling from \(u\) to \(v\) with reverse block equal to its negative adjoint preserves this property for any graph. Motion of the partition changes the summands while their sum still equals the physical norm.

At nucleation remove an orthogonal block and its reserve from the fluid and credit both to the newborn. At fission perform the same partition inside the parent and debit the gifted reserve. For integration the new coordinator can acquire a boundary block by ownership transfer. To fund a new state, embed the old field isometrically, append an orthogonal vector of norm squared \(b\), and debit member reserves by nonnegative amounts summing to \(b+R_{\rm new}\). Dissolution reassigns each owned block and reserve exactly once to a survivor or the fluid. Transfers for maintenance can also circulate between reserves. Each prescription leaves the right-hand side unchanged. A positive uniform birth cost would bound the simultaneous count by \(E/C_{\min}\). The identity itself imposes no such floor.

## T3. Arbitrarily many vortices, unbounded containment depth and reachable dimension

Construct one birth per integer tick. Keep an initial fluid reserve of \(W>0\) assigned to a founding parent and pass the unused tail down the active chain. At birth \(j\) split off a new child, endowing its independent phase plane with squared norm \(b_j=W/[j(j+1)]\). The child holds the remaining reserve \(W/(j+1)\). Equivalently embed a blank plane into the parent's active space and convert \(b_j\) of reserve to its field before transferring the plane. All previous phase planes remain occupied. A founding vortex can also be obtained by T6 before starting this clock. After \(n\) births the founder has a chain of \(n\) descendants and \(n\) independently specifiable phase circles under the supplies below. The telescoping sum gives \(W=\sum_{j=1}^n b_j+W/(n+1)\) at every finite stage. Time, count and depth are unbounded along the construction.

For a deterministic supply, encode \(s\in[0,1]\) in a fixed-radius auxiliary fluid plane by \((\cos(\pi s),\sin(\pi s))\) times a constant amplitude. On the middle-thirds Cantor set write \(s=\sum_{i\ge1}2\beta_i3^{-i}\). Split the odd and even digits into two binary fractions to obtain \(F(s)=(s',v)\). Every pair has a preimage by interleaving digits. Agreement in the first \(2k\) digits implies both coordinate errors are at most \(2^{-k}\). On each complementary interval interpolate linearly between its endpoint values. The extension is continuous since the image diameter of any shrinking gap tends to zero by uniform continuity on its endpoints. Surjectivity already holds on the Cantor set. At birth replace the stored supply by \(s'\) and set the new phase to \(2\pi v\).

Fix all initial data except \(s_0\). For any desired terminal remainder and \(n\) phases, choose preimages backwards, one birth at a time. Conversely, the final field reads out the remainder on its semicircle and each phase on its own nonzero circle. The resulting compact parameter space embeds continuously and injectively into the Hausdorff field space. Its image is homeomorphic to \([0,1]\times\mathbb T^n\), of covering dimension \(n+1\). A relation giving every phase on each circle as a possible successor from a single fixed initial state has image \(\mathbb T^n\), of dimension \(n\). Only the relational construction branches from one fully specified point. The deterministic construction uses infinite precision and a continuous, non-Lipschitz supply map. Distinguishability of these states at fixed precision does not follow. The supply and dimension argument adapts the predecessor's explicit construction. [ICV manuscript, §4–5](https://github.com/AwakeningOS/inductive-closed-vortex/blob/main/paper/PAPER_EN.md)

## T4. Causal return and propagation speed

Fix a chain with \(L\) edges and a local update that reads a single previous layer per hop. Put a mobile packet of norm \(\sqrt B>0\) in the leaf for a readout. Two otherwise identical leaf states give packet signs \(+\) and \(-\). Equivalently a quiescent nonzero sign controls a reflection of an arriving blank spotlight. At each hop apply the quarter-turn \((x_{\rm parent},x_{\rm child})\mapsto(x_{\rm child},-x_{\rm parent})\) in the two packet slots, starting from an empty parent. All such turns preserve norm. At time \(L\) the root packet slots differ by \(2\sqrt B\), independent of \(L\). An internal sign-controlled rotation can write this into a root core plane. By induction an output after \(k\) synchronous local steps depends only on its radius-\(k\) neighborhood. The root agrees for \(k<L\), establishing the locality lower bound. If the spotlight starts at the root, a downward positioning pass costs another \(L\) hops. The construction uses a scheduled path and a fixed instantaneous budget for one message.

## T5. Local restoration under deterministic and stochastic noise

### Deterministic gap and noise assumptions

With \(w\) simultaneously excited sign slots and total spotlight \(B_{\rm spot}\), the two representatives of one slot can be \(\pm\sqrt{B_{\rm spot}/w}\), separated by \(D=2\sqrt{B_{\rm spot}/w}\). A disturbance of norm at most \(\sigma<D/2\) cannot change the sign. Restore the nominal sign at each hop using the reserve and the discrete read/write rule. Induction gives exact symbolic return in \(L\) hop operations. At \(\sigma=D/2\) both input balls contain the midpoint, so a uniform zero-error decoder is impossible.

For the stochastic bounds below, \(0\le p\le 1/2\), each wire has a fresh independent binary symmetric channel (BSC), and a three-input majority gate computes its output reliably. The terminal bundle decoder is reliable. A separate output flip of probability \(g\) multiplies the small-bias derivative by \(1-2g\). A forced last noisy output also gives an error floor of at least \(g\). Noise on formulas with unreliable gates and communication across independent noisy wires are different models. The global observation of all leaves in a top-down broadcast tree has a different reconstruction problem. [Hajek & Weller](https://experts.illinois.edu/en/publications/on-the-maximum-tolerable-noise-for-reliable-computation-by-formul/) · [Evans et al.](https://users.cms.caltech.edu/~schulman/Papers/evansKPS00Ising.pdf) · [von Neumann](https://doi.org/10.1515/9781400882618-003)

### Disjoint witnesses and collapse to bounded width

Write \(H(r)=3r^2-2r^3\), \(b=1-2p\), \(F(q)=H(p+bq)\). For disjoint witness trees conditioned on the source bit, the three erroneous inputs are independent. A majority is wrong on two or three wrong inputs, giving exactly \(q_{k+1}=F(q_k)\). In bias coordinates \(u=1-2q\),
\[
 u^+=\tfrac32bu-\tfrac12b^3u^3 .
\]
For \(b>2/3\) the positive fixed bias is \(u_*=\sqrt{(3b-2)/b^3}\). The map is increasing on \([0,1]\). The sign of \(u^+-u\) on each side of \(u_*\) shows monotone convergence to \(u_*\) for any initial positive bias, including perfect witnesses. For \(b\le2/3\) all positive biases decrease to zero, including at equality where the cubic term remains. Thus \(p<1/6\) is exact for this recursion. With \(p=0\) and a perfect source the error stays zero.

After a 1-to-3-to-1 collapse, all new copies share the preceding decision. The effective single-hop BSC has flip rate \(h=H(p)\). Cascading it \(L\) times gives error \([1-(1-2h)^L]/2\). More generally assume at most \(W\) outputs per layer, at most \(d\) incoming noisy wires per output, and no stateful side channel bypassing a cut. Represent each BSC as a perfect wire with probability \(1-2p\) and an independent fair bit otherwise. A whole cut resets independently of the source with probability at least \(a=(2p)^{dW}\). Revealing reset flags (and input-independent wiring) can only improve inference. After any complete reset the output is independent of the source, giving
\[
 I(X;Y_L)\le H(X)(1-a)^L,\qquad P_e\ge[1-(1-a)^L]/2
\]
for the latter inequality with a uniform source. This argument permits time-inhomogeneous layers. Width alone gives no bound if one gate can read arbitrarily many fresh parallel wires or repeatedly consult the source after a cut. For uniform \(W\), \(0<p<1/2\), and \(P_e\le\delta<1/2\), it follows that
\[
 W\ \ge\ \frac{\log[L/(-\log(1-2\delta))]}{d\log(1/(2p))}.
\]
This lower bound concerns a width cap across the whole path. It does not require each layer of every nonuniform design to meet that value.

### A single discovery, logarithmic bundles and an exact clock

At layer zero there is exactly one source. In each of \(L\) layers, each of \(w\) reliable majority gates samples three previous parents independently and uniformly with replacement, then reads them through independent BSCs. On the first layer every parent address resolves to the one source. For an erroneous fraction \(x\) of the previous bundle, the next count conditional on its complete state is \({\rm Binomial}(w,F(x))\), averaging over fresh addresses and wire noise. This statement holds in the presence of shared ancestors precisely because it conditions on the previous bundle.

For \(p<1/6\), set \(\alpha=(1-u_*/\sqrt3)/2\). It is strictly between the lower fixed error and \(1/2\). Put \(\gamma=\alpha-F(\alpha)>0\). If the previous fraction is at most \(\alpha\), monotonicity and Hoeffding give escape probability at most \(\exp(-2w\gamma^2)\). Starting from a correct source and taking a union bound gives
\[
  P_e\le L e^{-2w\gamma^2},\qquad
  w=\text{smallest odd integer at least }\frac{\log(L/\delta)}{2\gamma^2}.
\]
A final majority is correct whenever no escape occurs. This bound is over the addresses and the independent flips. Some fixed address schedule achieves at most the average error for a uniform bit. Complement symmetry gives the same error for either source value on any fixed schedule. Together with the reset bound this proves the logarithmic order for fixed \(0<p<1/6\) and \(\delta\) bounded away from \(1/2\). The sufficient constant grows near the threshold. A minimum size for each layer of an arbitrary DAG or an optimal threshold for every possible circuit does not follow. [Makur, Mossel & Polyanskiy](https://arxiv.org/abs/1811.03946)

Specify storage and timing to connect this channel to \(E_0\). Choose \(B_q+B_{\rm spot}\le E_0\). Give quiescent register \(j\) squared radius \(6B_q/(\pi^2j^2)\). Two banks of \(w\) signs suffice to stream the layers. The initial bank needs only the source sign. One additional ideal phase register can hold the serial tally \(0,\ldots,w\) on distinct angles. A sequential gate lane holds four sign slots, each of norm \(D/2\). With \(m\ge1\) lanes choose \(mD^2\le B_{\rm spot}\). In a batch read three addressed signs in three ticks through their BSCs. On tick four compute majority, write its sign into the destination bank and release the lane. A sign can be read as a classical control and written by reflecting a fixed-radius destination slot. Loading or releasing a blank amplitude exchanges its squared norm with reserve. Thus instantaneous quiescent plus spotlight plus remaining reserve is exactly \(E_0\), including at the busiest tick. The old bank remains readable until all new signs have been written. Read/count one final sign per tick and commit the decision in one tick. The exact latency **in this clock model** is
\[
 T(L,\delta)=4L\lceil w/m\rceil+w+1 .
\]
The clock treats one addressed read and one reliable count increment as unit operations. It starts with the spotlight at the leaf. It omits wire propagation time within a layer and physical synthesis of the address schedule. Randomness can be specified as an independent tape or a distribution on initial conditions. A finite experiment uses a finite tape. Hybrid sign writes need not be invertible. A reversible extension would also have to store its garbage, for example in additional ideal quiescent signs with a summable allocation.

These bounds assume noiseless waiting, exact sign access or a readout whose precision scales with the slot radius, and a BSC rate independent of that radius after activation. With a uniform additive read error \(\varepsilon\), a quiescent sign with amplitude at most \(\varepsilon\) has overlapping readout balls. For the stated allocation, guaranteed recall requires \(j<\sqrt{6B_q}/(\pi\varepsilon)\). The counter's angular spacing also decreases as \(w\) increases. A noiseless bit cannot be inferred by amplifying an already ambiguous quiescent observation.

A real \(d\)-dimensional root of radius \(\sqrt{E_0}\) supporting readings with additive error radius \(\varepsilon\) has at most \((1+\sqrt{E_0}/\varepsilon)^d\) robust codewords by packing disjoint \(\varepsilon\)-balls into the enlarged ball. Use \(2d\) for complex coordinates. Returning one addressed bit at a time is compatible with this bound. Simultaneous robust storage of \(n\) independent bits requires at least \(2^n\) distinguishable codewords. A scan exciting each of \(d\) modes once to squared amplitude at least \(\varepsilon^2\) needs at least \(\lceil d\varepsilon^2/E_0\rceil\) ticks. This scan bound concerns a full revisit, not a requested address already known to the reader.

## T6. Genesis from a vortex-free state

Take a vortex-free real three-coordinate patch. Let \(a,\omega>0\) and set
\[
 J(x,y,z)=\begin{pmatrix}0&-\omega&axz\\ \omega&0&ayz\\-axz&-ayz&0\end{pmatrix},
 \qquad \dot\Phi=J(\Phi)\Phi.
\]
Writing \(u=x^2+y^2,\ M=u+z^2\), direct multiplication yields \(\dot M=0,\ \dot u=2a u(M-u)\), while \(x\dot y-y\dot x=\omega u\). The plane phase advances at \(\omega\). For \(0<u_0<M\),
\[
 u(t)=\frac{M}{1+(M/u_0-1)e^{-2aMt}} .
\]
For a common maintenance rule require circulation above \(c\) for a dwell time \(h>0\) with \(0<\omega u_0<c<\omega M\). The crossing time is
\[
 t_c=\frac1{2aM}\log\!\left[(M/u_0-1)\frac{c}{\omega M-c}\right].
\]
Promote the plane at \(t_c+h\). The circulation stays above the threshold thereafter. A norm-preserving disturbance with \(0<u<M\) again tends to \(M\), which supplies a basin of recovery. These precise hypotheses matter. The zero-plane solution \(u_0=0\) never nucleates and pure rigid rotation need not concentrate anything. “Spontaneous” here means autonomous threshold crossing with zero initial vortex owners. The nonlinear tensor specifies preferred interaction planes.

Use two independent blocks with \(M=1,a=1/2,\omega=1\), initial plane energies \(1/4,1/10\), threshold \(3/4\), dwell 1. The birth times are \(1+\log9\) and \(1+\log27\). Until the first time the fluid owns both planes. At each birth transfer the plane and \(1/8\) of the initially unallocated \(1/4\) reserve to its new owner. After the second birth pool the two reserves and create a fresh coordinator coordinate of amplitude \(1/2\). Make both vortices children of the new owner. Its elementary rank is one, its nested rank is five, and the global ledger is \(2+1/4\) throughout. The original vortex survives strictly below the new root. This last event proves structural feasibility. Whether the engine's four empirical individuality tests select such an event is a separate measurement in E3.

## Verification and scope

The exact checks use rational and symbolic matrices, exact periodic expansions of rational Cantor addresses, and rational ledger and packet states. The numerical checks use 90 decimal digits for analytic derivatives, noisy count kernels and finite-depth tail certificates. The count kernel explicitly propagates a probability vector, including the one-source first layer. The spotlight witness draws each noisy wire separately and accounts for scratch slots and reserve at each clock phase. A finite witness checks an implementation of the algebra. The proofs above establish the quantified statements. [Verifier](../src/hrv_theory/verify.py) · [Channel calculations](../src/hrv_theory/channel.py) · [Primary results](../results/hrv_part1_theorems.json)

The literature search used “broadcasting random directed acyclic graphs”, “maximum tolerable noise three-input formulas”, “Cantor supply reachable dimension”, and “multi-branch shell model dual cascades”. Shell-model simulations motivate energy transfer across interacting modes. They do not establish the logistic nucleation law above. No broad priority claim is needed for this construction. [Tuteri, Chibbaro & Alexakis](https://arxiv.org/abs/2603.11892)

