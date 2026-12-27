---
title: "HyperNova by Hand"
date: "2024-08-05"
summary: "Part 2 of the series: a step-by-step walkthrough of HyperNova's multi-folding scheme for Linearised Committed CCS (LCCCS) and Committed CCS (CCCS) instances, including additively homomorphic Pedersen commitments and a single final IPA opening."
tags:
  - "Folding Schemes"
  - "Sum-Check"
  - "Zero-Knowledge Proofs"
series: "By Hand"
seriesPart: 2
originalUrl: "https://anoma.net/blog/hypernova-by-hand"
originalVenue: "Anoma Blog"
notebookUrl: "https://github.com/Acentelles/blogposts/tree/main/hypernova"
ipynbUrl: "/notebooks/hypernova-by-hand.ipynb"
interactive: true
draft: false
---

> *I'd like to thank Nicolas Mohnblatt for brainstorming, discussing and reviewing this article, and for his many shared insights, and Srinath Setty for providing the inspiration for this work and feedback.*
> *This article wouldn't have been possible without them. All mistakes are my own.*

This article was originally written as a SageMath Jupyter notebook, available [here](https://github.com/Acentelles/blogposts/tree/main/hypernova). You can run every code cell directly on this page via **Enable Interactive Mode** above, or download the updated `.ipynb` file.

## From SuperSpartan to HyperNova

In [part 1: SuperSpartan by Hand](/blog/superspartan-by-hand), we proved a single CCS instance with two sum-checks:

1. **Outer sum-check** ($\log m$ rounds): collapses $m$ row constraints into three linear inner claims $(r,\; \{T_1, T_2, T_3\})$ where $T_j = \sum_{y \in \{0,1\}^{\log n}} \widetilde{M}_j(r, y) \cdot \widetilde{z}(y)$.
2. **Batched inner sum-check** ($\log n$ rounds) + **commitment opening**: proves $T_1, T_2, T_3$ and opens the witness commitment at the final point.

Suppose we now want to prove $N$ iterations of a computation (Incrementally Verifiable Computation, IVC). Running SuperSpartan naively $N$ times would force $N$ inner sum-checks and $N$ expensive polynomial commitment openings.

> **The core idea of HyperNova:** At each step, **do not run the inner sum-check and do not open any commitment.** Instead, package the leftover linear claims $(r,\; \{v_1, \dots, v_t\})$ into an accumulated **Linearised Committed CCS (LCCCS)** instance, fold the next incoming **Committed CCS (CCCS)** instance into it using a single outer sum-check and a single linear commitment combination $C_{\text{acc}} \leftarrow C_{\text{acc}} + \rho \cdot C_{\text{new}}$, and run the inner sum-check and commitment opening **only once** at the very end.

## CCCS and LCCCS

Recall from Part 1 that a CCS structure $s = ([M_1, \dots, M_t], [S_1, \dots, S_q], [c_1, \dots, c_q])$ with $m \times n$ matrices defines a relation on $z = (\omega, \mathrm{io}) \in \mathbb{F}^n$ (where $\mathrm{io}$ ends in the constant $1$, matching $z = (\omega, x, 1)$ from Part 1):

$$
\forall x \in \{0,1\}^{\log m}, \qquad \sum_{i=1}^{q} c_i \cdot \prod_{j \in S_i} \left(\sum_{y \in \{0,1\}^{\log n}} \widetilde{M}_j(x, y) \cdot \widetilde{z}(y)\right) = 0.
$$

To fold CCS instances cleanly across iterations while keeping the witness $\omega$ hidden, HyperNova defines two committed relations:

1. **Committed CCS ($\mathcal{R}_{\text{CCCS}}$):** a standard CCS instance $(C, \mathrm{io})$ paired with a private witness $\omega$ such that $C = \mathsf{Commit}(\omega)$ and $z = (\omega, \mathrm{io})$ satisfies the CCS equation above (with trailing constant $u = 1$ inside $\mathrm{io}$).
2. **Linearised Committed CCS ($\mathcal{R}_{\text{LCCCS}}$):** a running accumulator $(C, u, \mathrm{io}, r, \{v_1, \dots, v_t\})$ paired with a private witness $\omega$ such that $C = \mathsf{Commit}(\omega)$ and, for every $j \in \{1, \dots, t\}$,

$$
v_j = \sum_{y \in \{0,1\}^{\log n}} \widetilde{M}_j(r, y) \cdot \widetilde{z}(y), \qquad z = (\omega, \mathrm{io}).
$$

> **Why does LCCCS replace $1$ with a scalar $u$?** The trailing $1$ in $z = (\omega, \mathrm{x}, 1)$ lets matrix rows express constants and degree-$1$ constraints (such as $(x_2 + x_1) \cdot 1 - x = 0$). When we fold an accumulated vector $z^{(1)}$ (ending in $u^{(1)}$) with a fresh $z^{(2)}$ (ending in $1$) via $z_{\text{acc}} = z^{(1)} + \rho \cdot z^{(2)}$, that constant slot becomes $u_{\text{acc}} = u^{(1)} + \rho$ instead of $1$. Generalizing the trailing $1$ to a public scalar $u$ keeps the relation closed under linear combinations.

One **multi-folding step** takes an accumulated instance $R_{\text{acc}} \in \mathcal{R}_{\text{LCCCS}}$ and a fresh instance $R_{\text{new}} \in \mathcal{R}_{\text{CCCS}}$, and produces a new accumulated instance $R'_{\text{acc}} \in \mathcal{R}_{\text{LCCCS}}$:

$$
\mathcal{R}_{\text{LCCCS}} \times \mathcal{R}_{\text{CCCS}} \longrightarrow \mathcal{R}_{\text{LCCCS}}.
$$

> "Multi-folding" refers to the fact that HyperNova can fold multiple LCCCS and CCCS instances at once (even across different shapes). In our Fibonacci example, every iteration shares the same $4 \times 8$ CCS structure $s = ([M_1, M_2, M_3], [\{1, 2\}, \{3\}], [1, -1])$.

## Setup: Two Fibonacci iterations with commitments

We fold two consecutive iterations of Part 1's Fibonacci step function:

```rust
// i-th iteration
fibonacci(x_2, x_1, y_2, y_1) {
    x = x_1 + x_2 // Fibonacci
    y = y_1 * y_2 // Multiplicative Fibonacci
    t = x * y     // Fibonacci * (Multiplicative Fibonacci)
    (x, y, t)
}
```

- **Iteration 1:** inputs $(x_2, x_1, y_2, y_1) = (0, 1, 2, 3) \implies (x, y, t) = (1, 6, 6)$, giving $z^{(1)} = (0, 1, 1, 2, 3, 6, 6, 1)$.
- **Iteration 2:** inputs $(x_2, x_1, y_2, y_1) = (1, 1, 3, 6) \implies (x, y, t) = (2, 18, 36)$, giving $z^{(2)} = (1, 1, 2, 3, 6, 18, 36, 1)$.

### Witness/public split and Pedersen commitments

In HyperNova, $z = (\omega, \mathrm{io}) \in \mathbb{F}^n$ is split into two equal halves of length $n/2 = 4$:
- **Private witness half $\omega \in \mathbb{F}^4$** (indices $0, 1, 2, 3$, where top column bit $y_3 = 0$): we treat $(x_2, x_1, x, y_2)$ as private and commit to $\omega$.
- **Public half $\mathrm{io} \in \mathbb{F}^4$** (indices $4, 5, 6, 7$, where top column bit $y_3 = 1$): holds $(y_1, y, t, u)$, known to both prover and verifier.

To commit to $\omega \in \mathbb{F}_{101}^4$ with an **additively homomorphic** commitment over our exact scalar field $\mathbb{F}_{101}$, we pick the elliptic curve $E(\mathbb{F}_{89}) : y^2 = x^3 + x + 9$, whose group order is **exactly $101$** (prime). With four public generators $G = (G_0, G_1, G_2, G_3) \in E(\mathbb{F}_{89})^4$, the Pedersen vector commitment is

$$
C(\omega) := \langle \omega, G \rangle = \sum_{j=0}^{3} \omega_j \cdot G_j \in E(\mathbb{F}_{89}),
$$

which satisfies $C(\omega^{(1)}) + \rho \cdot C(\omega^{(2)}) = C(\omega^{(1)} + \rho \cdot \omega^{(2)})$.

```python
# Shared setup from Part 1 over GF(101)
k = GF(101)
R = PolynomialRing(k, 10, "x1, x2, y1, y2, y3, x11, x22, y11, y22, y33")
x1, x2, y1, y2, y3, x11, x22, y11, y22, y33 = R.gens()

eqx = ((1 - x1)*(1 - x11) + x1*x11) * ((1 - x2)*(1 - x22) + x2*x22)
eqy = ((1 - y1)*(1 - y11) + y1*y11) * ((1 - y2)*(1 - y22) + y2*y22) * ((1 - y3)*(1 - y33) + y3*y33)
row = x1 + 2*x2
col = y1 + 2*y2 + 4*y3

M1 = Matrix(k, [[1,1,0,0,0,0,0,0],[0,0,0,0,1,0,0,0],[0,0,1,0,0,0,0,0],[0,0,0,0,0,0,0,0]])
M2 = Matrix(k, [[0,0,0,0,0,0,0,1],[0,0,0,1,0,0,0,0],[0,0,0,0,0,1,0,0],[0,0,0,0,0,0,0,0]])
M3 = Matrix(k, [[0,0,1,0,0,0,0,0],[0,0,0,0,0,1,0,0],[0,0,0,0,0,0,1,0],[0,0,0,0,0,0,0,0]])

def Mi_linear(Mi):
    return sum([
        Mi[Integer(row(x1=a1, x2=a2))][Integer(col(y1=b1, y2=b2, y3=b3))]
        * eqx(x1=a1, x2=a2, x11=x11, x22=x22)
        * eqy(y1=b1, y2=b2, y3=b3, y11=y11, y22=y22, y33=y33)
        for a1 in [0,1] for a2 in [0,1]
        for b1 in [0,1] for b2 in [0,1] for b3 in [0,1]
    ])

def z_linear(zi):
    return sum([
        zi[Integer(col(y1=b1, y2=b2, y3=b3))]
        * eqy(y1=b1, y2=b2, y3=b3, y11=y11, y22=y22, y33=y33)
        for b1 in [0,1] for b2 in [0,1] for b3 in [0,1]
    ])

def Mi_z_prod(Mi_mle, z_mle):
    return sum([
        Mi_mle(y11=b1, y22=b2, y33=b3) * z_mle(y11=b1, y22=b2, y33=b3)
        for b1 in [0,1] for b2 in [0,1] for b3 in [0,1]
    ])

M1_mle, M2_mle, M3_mle = Mi_linear(M1), Mi_linear(M2), Mi_linear(M3)
```

```python
# Elliptic curve of exact prime order 101 matching our scalar field GF(101)
E = EllipticCurve(GF(89), [1, 9])
G_pts = [E(0, 3), E(1, 10), E(3, 22), E(5, 36)]

def msm(scalars, bases):
    return sum(Integer(s) * B for s, B in zip(scalars, bases))

# Two Fibonacci iterations split into private witness w (y3=0) and public io (y3=1, ending in u=1)
w1, io1 = vector(k, [0, 1, 1, 2]), vector(k, [3, 6, 6, 1])
w2, io2 = vector(k, [1, 1, 2, 3]), vector(k, [6, 18, 36, 1])
z1 = vector(k, list(w1) + list(io1))
z2 = vector(k, list(w2) + list(io2))
z1_mle, z2_mle = z_linear(z1), z_linear(z2)

# Prover commits to each private witness
C1, C2 = msm(w1, G_pts), msm(w2, G_pts)
(E.order(), C1, C2)
```

```text
(101, (73 : 13 : 1), (32 : 71 : 1))
```

## Iteration 1 (Base Case: CCCS to LCCCS)

In the first iteration, the accumulator is empty ($R_{\text{acc}}^{(0)} = \bot$), so we only process the incoming CCCS instance $R^{(1)} = (C^{(1)}, \mathrm{io}^{(1)})$ with witness $\omega^{(1)}$.

Just as in Part 1, writing $H_i(X) := \sum_{y \in \{0,1\}^3} \widetilde{M}_i(X, y)\widetilde{z}^{(1)}(y)$ for each $i \in \{1, 2, 3\}$, the CCS constraint is $G^{(1)}(x) = 0$ for all $x \in \{0,1\}^2$, where

$$
G^{(1)}(X) := H_1(X) \cdot H_2(X) - H_3(X).
$$

The verifier samples $\beta^{(1)} = (91, 30)$ (pinned here so the walkthrough stays reproducible; in interactive mode you can change any challenge and re-run) and runs the 2-round outer sum-check on $Q^{(1)}(X) := G^{(1)}(X) \cdot \widetilde{eq}(\beta^{(1)}, X)$ (individual degree $\le 3$).

```python
# Prover builds G^(1) and Q^(1); Verifier samples beta^(1) = (91, 30)
H1, H2, H3 = Mi_z_prod(M1_mle, z1_mle), Mi_z_prod(M2_mle, z1_mle), Mi_z_prod(M3_mle, z1_mle)
G_poly1 = H1 * H2 - H3

beta1 = (k(91), k(30))
Q_poly1 = G_poly1 * eqx(x1=beta1[0], x2=beta1[1])

# Round 1: Prover sends s1(X1); Verifier checks sum == 0, deg <= 3, samples r1_1 = 95
s1 = sum([Q_poly1(x22=a2) for a2 in [0,1]])
r1 = (k(95), k(70))
r1_ok = (s1(x11=0) + s1(x11=1) == 0 and s1.degree(x11) <= 3)

# Round 2: Prover sends s2(X2); Verifier checks sum == s1(95), deg <= 3, samples r1_2 = 70
s2 = Q_poly1(x11=r1[0])
r2_ok = (s2(x22=0) + s2(x22=1) == s1(x11=r1[0]) and s2.degree(x22) <= 3)

(s1, s2, r1_ok, r2_ok)
```

```text
(-37*x11^3 - 35*x11^2 - 29*x11, 13*x22^3 + 7*x22^2 - 27*x22 - 28, True, True)
```

At the end of Round 2, the verifier must check $s_2(r^{(1)}_2) = \widetilde{eq}(\beta^{(1)}, r^{(1)}) \cdot G^{(1)}(r^{(1)})$. The prover sends the three claimed scalar values

$$
v_i := H_i(r^{(1)}) = \sum_{y \in \{0,1\}^3} \widetilde{M}_i(r^{(1)}, y) \cdot \widetilde{z}^{(1)}(y) \qquad (i \in \{1, 2, 3\}),
$$

and the verifier checks the outer sum-check equation using $(v_1, v_2, v_3)$:

$$
s_2(r^{(1)}_2) \stackrel{?}{=} \widetilde{eq}(\beta^{(1)}, r^{(1)}) \cdot (v_1 \cdot v_2 - v_3).
$$

```python
# Prover sends claimed evaluations (v1, v2, v3) at r^(1) = (95, 70)
v1 = H1(x11=r1[0], x22=r1[1])
v2 = H2(x11=r1[0], x22=r1[1])
v3 = H3(x11=r1[0], x22=r1[1])

# Verifier checks outer sum-check against s2(70)
outer1_ok = (s2(x22=r1[1]) == (v1 * v2 - v3) * eqx(x1=beta1[0], x2=beta1[1], x11=r1[0], x22=r1[1]))
((v1, v2, v3), outer1_ok)
```

```text
((37, -48, -8), True)
```

Here is where HyperNova diverges from SuperSpartan: **we stop here.** Instead of running a 3-round inner sum-check to verify $(v_1, v_2, v_3)$, we package those unverified claims into our first accumulated LCCCS instance:

$$
R_{\text{acc}}^{(1)} = \bigl(C^{(1)},\; u^{(1)} = 1,\; \mathrm{io}^{(1)},\; r^{(1)} = (95, 70),\; \{v_1, v_2, v_3\}\bigr) \in \mathcal{R}_{\text{LCCCS}}.
$$

Checking $R_{\text{acc}}^{(1)}$ later will prove that $(v_1, v_2, v_3)$ were honest, which by the check `outer1_ok` above proves that Iteration 1's CCS relation held.

## Iteration 2 (Multi-Folding: LCCCS + CCCS to LCCCS)

Now Iteration 2 arrives as a fresh CCCS instance $R^{(2)} = (C^{(2)}, \mathrm{io}^{(2)})$ with witness $\omega^{(2)}$, and we want to fold $R_{\text{acc}}^{(1)} \in \mathcal{R}_{\text{LCCCS}}$ and $R^{(2)} \in \mathcal{R}_{\text{CCCS}}$ into a single $R_{\text{acc}}^{(2)} \in \mathcal{R}_{\text{LCCCS}}$.

### Rewriting LCCCS claims onto the same hypercube

How can we combine $R_{\text{acc}}^{(1)}$ (three evaluation claims $v_j = H_j(r^{(1)})$) with $R^{(2)}$ (a zero-check $G^{(2)}(x) = 0$ on $\{0,1\}^2$) inside **one** sum-check?

The trick is **Lemma 6 of HyperNova**: because each $H_j(X) = \sum_{y \in \{0,1\}^3} \widetilde{M}_j(X, y) \cdot \widetilde{z}^{(1)}(y)$ is already a multilinear polynomial in $X = (X_1, X_2)$, it equals its own multilinear extension:

$$
H_j(r^{(1)}) = \sum_{x \in \{0,1\}^2} \widetilde{eq}(r^{(1)}, x) \cdot H_j(x).
$$

Defining $L_j(X) := \widetilde{eq}(r^{(1)}, X) \cdot H_j(X)$ (individual degree $\le 2$), each LCCCS claim $v_j = H_j(r^{(1)})$ becomes a sum over the **exact same hypercube $\{0,1\}^2$** as the incoming CCCS zero-check $0 = \sum_{x \in \{0,1\}^2} Q^{(2)}(x)$ where $Q^{(2)}(X) := \widetilde{eq}(\beta^{(2)}, X) \cdot G^{(2)}(X)$ (individual degree $\le 3$)!

```python
# Rewrite the three LCCCS claims v_j = H_j(r^(1)) as hypercube sums over {0,1}^2
L1 = eqx(x1=r1[0], x2=r1[1]) * H1
L2 = eqx(x1=r1[0], x2=r1[1]) * H2
L3 = eqx(x1=r1[0], x2=r1[1]) * H3

# Sanity check: Lemma 6 identity holds on L1
sum([L1(x11=a1, x22=a2) for a1 in [0,1] for a2 in [0,1]]) == v1
```

```text
True
```

### Batching all four sums into one outer sum-check

The verifier samples a batching challenge $\gamma = 23$ and a fresh zero-check challenge $\beta^{(2)} = (26, 39)$ for $R^{(2)}$, combining all four hypercube sums into a single polynomial $g(X)$ of individual degree at most $3$:

$$
g(X) := \gamma L_1(X) + \gamma^2 L_2(X) + \gamma^3 L_3(X) + \gamma^4 Q^{(2)}(X),
$$

whose target sum is

$$
T_g := \gamma v_1 + \gamma^2 v_2 + \gamma^3 v_3 + \gamma^4 \cdot 0 = \sum_{x \in \{0,1\}^2} g(x).
$$

```python
# Verifier samples gamma = 23 and beta^(2) = (26, 39)
gamma = k(23)
beta2 = (k(26), k(39))

# Prover builds incoming G^(2), Q^(2), and combined polynomial g(X)
H2_1, H2_2, H2_3 = Mi_z_prod(M1_mle, z2_mle), Mi_z_prod(M2_mle, z2_mle), Mi_z_prod(M3_mle, z2_mle)
G_poly2 = H2_1 * H2_2 - H2_3
Q_poly2 = G_poly2 * eqx(x1=beta2[0], x2=beta2[1])

g_lcccs = gamma * L1 + gamma^2 * L2 + gamma^3 * L3
g = g_lcccs + gamma^4 * Q_poly2
target_g = gamma * v1 + gamma^2 * v2 + gamma^3 * v3 + gamma^4 * 0

(target_g, sum([g(x11=a1, x22=a2) for a1 in [0,1] for a2 in [0,1]]) == target_g)
```

```text
(30, True)
```

#### Combined outer sum-check (Rounds 1 and 2)

Prover and verifier now run one 2-round sum-check on $\sum_{x \in \{0,1\}^2} g(x) = 30$, producing a fresh random row point $r^{(2)} = (64, 67)$:

```python
# Round 1: Prover sends s'_1(X1); Verifier checks sum == target_g and deg <= 3, samples r2_1 = 64
sp1 = sum([g(x22=a2) for a2 in [0,1]])
r2 = (k(64), k(67))
sp1_ok = (sp1(x11=0) + sp1(x11=1) == target_g and sp1.degree(x11) <= 3)

# Round 2: Prover sends s'_2(X2); Verifier checks sum == s'_1(64) and deg <= 3, samples r2_2 = 67
sp2 = g(x11=r2[0])
sp2_ok = (sp2(x22=0) + sp2(x22=1) == sp1(x11=r2[0]) and sp2.degree(x22) <= 3)

(sp1, sp2, sp1_ok, sp2_ok)
```

```text
(-37*x11^3 - 11*x11^2 + 19*x11 - 21, -x22^3 - 22*x22^2 - 28*x22 - 36, True, True)
```

> **Try breaking it (catching a bad incoming witness):** If a cheating prover corrupts Iteration 2's output from $t = 36$ to $37$ in `z2_bad`, the $\gamma^4 Q^{(2)}$ term no longer sums to $0$, so Round 1's sum check `sp1_bad(0) + sp1_bad(1) == 30` fails immediately with `-31 != 30`.

```python
# Cheating prover corrupts t=36 -> 37 in Iteration 2 (leaves honest state untouched)
z2_bad = vector(k, [1, 1, 2, 3, 6, 18, 37, 1])
z2_bad_mle = z_linear(z2_bad)
G2_bad = Mi_z_prod(M1_mle, z2_bad_mle) * Mi_z_prod(M2_mle, z2_bad_mle) - Mi_z_prod(M3_mle, z2_bad_mle)
g_bad = g_lcccs + gamma^4 * G2_bad * eqx(x1=beta2[0], x2=beta2[1])
sp1_bad = sum([g_bad(x22=a2) for a2 in [0,1]])

(sp1_bad(x11=0) + sp1_bad(x11=1), target_g, sp1_bad(x11=0) + sp1_bad(x11=1) == target_g)
```

```text
(-31, 30, False)
```

### Closing the outer sum-check and folding with rho

At the end of Round 2, the verifier must check $s'_2(r^{(2)}_2) = g(r^{(2)})$. Expanding $g(r^{(2)})$ shows it depends on just **six** scalar inner evaluations at the *same* row point $r^{(2)} = (64, 67)$:

$$
\sigma_i := \sum_{y \in \{0,1\}^3} \widetilde{M}_i(r^{(2)}, y) \cdot \widetilde{z}^{(1)}(y), \qquad \theta_i := \sum_{y \in \{0,1\}^3} \widetilde{M}_i(r^{(2)}, y) \cdot \widetilde{z}^{(2)}(y) \qquad (i \in \{1, 2, 3\}).
$$

Given $(\sigma_1, \sigma_2, \sigma_3)$ and $(\theta_1, \theta_2, \theta_3)$ from the prover, the verifier checks the outer sum-check equation directly against $s'_2(r^{(2)}_2)$:

$$
s'_2(r^{(2)}_2) \stackrel{?}{=} (\gamma \sigma_1 + \gamma^2 \sigma_2 + \gamma^3 \sigma_3) \cdot \widetilde{eq}(r^{(1)}, r^{(2)}) + \gamma^4 (\theta_1 \cdot \theta_2 - \theta_3) \cdot \widetilde{eq}(\beta^{(2)}, r^{(2)}).
$$

```python
# Prover computes and sends sigmas (from z1) and thetas (from z2) at r^(2) = (64, 67)
sigma1, sigma2, sigma3 = H1(x11=r2[0], x22=r2[1]), H2(x11=r2[0], x22=r2[1]), H3(x11=r2[0], x22=r2[1])
theta1, theta2, theta3 = H2_1(x11=r2[0], x22=r2[1]), H2_2(x11=r2[0], x22=r2[1]), H2_3(x11=r2[0], x22=r2[1])

# Verifier checks s'_2(67) == g(64, 67) using the claimed sigmas and thetas
rhs_iter2 = (
    (gamma * sigma1 + gamma^2 * sigma2 + gamma^3 * sigma3) * eqx(x1=r1[0], x2=r1[1], x11=r2[0], x22=r2[1])
    + gamma^4 * (theta1 * theta2 - theta3) * eqx(x1=beta2[0], x2=beta2[1], x11=r2[0], x22=r2[1])
)
((sigma1, sigma2, sigma3), (theta1, theta2, theta3), sp2(x22=r2[1]) == rhs_iter2)
```

```text
((-9, -23, 49), (-18, 45, 3), True)
```

Now comes the magic of folding! Because $\sigma_i$ and $\theta_i$ share the **same matrix point $r^{(2)}$** and the **same matrices $\widetilde{M}_i$**, the verifier samples a single random folding challenge $\rho = 45$ and merges both instances linearly:

$$
\begin{aligned}
C_{\text{acc}} &= C^{(1)} + \rho \cdot C^{(2)}, & \mathrm{io}_{\text{acc}} &= \mathrm{io}^{(1)} + \rho \cdot \mathrm{io}^{(2)} \quad (\text{so } u_{\text{acc}} = 1 + \rho), \\
v'_i &= \sigma_i + \rho \cdot \theta_i = \sum_{y \in \{0,1\}^3} \widetilde{M}_i(r^{(2)}, y) \cdot \bigl(\widetilde{z}^{(1)}(y) + \rho \cdot \widetilde{z}^{(2)}(y)\bigr),
\end{aligned}
$$

while the prover privately folds the witness $\omega_{\text{acc}} = \omega^{(1)} + \rho \cdot \omega^{(2)}$.

```python
# Verifier samples folding challenge rho = 45 and folds public instance + commitment
rho = k(45)
C_acc = C1 + Integer(rho) * C2
io_acc = io1 + rho * io2
u_acc = io_acc[3]
vp1, vp2, vp3 = sigma1 + rho * theta1, sigma2 + rho * theta2, sigma3 + rho * theta3

# Prover folds private witness; by additive homomorphism, Commit(w_acc) == C_acc!
w_acc = w1 + rho * w2
(C_acc, C_acc == msm(w_acc, G_pts), io_acc, u_acc, (vp1, vp2, vp3))
```

```text
((35 : 33 : 1), True, (71, 8, 10, 46), 46, (-11, -18, -18))
```

Look at what just happened: we folded Iteration 1 and Iteration 2 into one LCCCS accumulator $R_{\text{acc}}^{(2)} = (C_{\text{acc}}, u_{\text{acc}}, \mathrm{io}_{\text{acc}}, r^{(2)}, \{v'_1, v'_2, v'_3\})$ with **one curve scalar multiplication, zero inner sum-checks, and zero commitment openings**. If we had $1{,}000$ Fibonacci iterations, we would simply repeat this exact folding step $998$ more times!

## Final Verification (Decider)

Since our example stops after two iterations, the verifier now acts as the **decider** and actually checks $R_{\text{acc}}^{(2)}$ once:
1. Run one batched 3-round inner sum-check to reduce $(v'_1, v'_2, v'_3)$ to a single point $r'' \in \mathbb{F}^3$.
2. Open the single folded commitment $C_{\text{acc}}$ once at $(r''_1, r''_2)$ via an Inner Product Argument (IPA).

### Step 1: One batched inner sum-check

The verifier samples $\alpha = 81$ and batches the three claims $v'_i = \sum_{y \in \{0,1\}^3} \widetilde{M}_i(r^{(2)}, y) \cdot \widetilde{z}_{\text{acc}}(y)$ (where $\widetilde{z}_{\text{acc}} = \widetilde{z}^{(1)} + \rho \widetilde{z}^{(2)}$) into one sum-check of individual degree $\le 2$:

$$
v' := v'_1 + \alpha v'_2 + \alpha^2 v'_3 = \sum_{y \in \{0,1\}^3} \Bigl(\widetilde{M}_1(r^{(2)}, y) + \alpha \widetilde{M}_2(r^{(2)}, y) + \alpha^2 \widetilde{M}_3(r^{(2)}, y)\Bigr) \cdot \widetilde{z}_{\text{acc}}(y).
$$

```python
# Verifier samples alpha = 81 and computes target v'; Prover builds batched inner polynomial
alpha = k(81)
v_target = vp1 + alpha * vp2 + alpha^2 * vp3

M_batched = (
    M1_mle(x11=r2[0], x22=r2[1])
    + alpha * M2_mle(x11=r2[0], x22=r2[1])
    + alpha^2 * M3_mle(x11=r2[0], x22=r2[1])
)
z_acc_mle = z1_mle + rho * z2_mle
inner_poly = M_batched * z_acc_mle

(v_target, sum([inner_poly(y11=b1, y22=b2, y33=b3) for b1 in [0,1] for b2 in [0,1] for b3 in [0,1]]) == v_target)
```

```text
(17, True)
```

Now run the 3 rounds over $Y_1, Y_2, Y_3$ with challenges $r'' = (77, 5, 30)$, checking both the round sum and $\deg(q_j) \le 2$ at every round:

```python
r_in = (k(77), k(5), k(30))

# Round 1 (free variable Y1)
q1 = sum([inner_poly(y22=b2, y33=b3) for b2 in [0,1] for b3 in [0,1]])
ok1 = (q1(y11=0) + q1(y11=1) == v_target and q1.degree(y11) <= 2)

# Round 2 (Y1 = 77, free variable Y2)
q2 = sum([inner_poly(y11=r_in[0], y33=b3) for b3 in [0,1]])
ok2 = (q2(y22=0) + q2(y22=1) == q1(y11=r_in[0]) and q2.degree(y22) <= 2)

# Round 3 (Y1 = 77, Y2 = 5, free variable Y3)
q3 = inner_poly(y11=r_in[0], y22=r_in[1])
ok3 = (q3(y33=0) + q3(y33=1) == q2(y22=r_in[1]) and q3.degree(y33) <= 2)

(q1, q2, q3, ok1 and ok2 and ok3)
```

```text
(32*y11^2 - 28*y11 - 44, -6*y22^2 - 12*y22 + 45, -35*y33^2 + 19*y33 - 24, True)
```

To close Round 3, the verifier must check

$$
q_3(r''_3) \stackrel{?}{=} \Bigl(\widetilde{M}_1(r^{(2)}, r'') + \alpha \widetilde{M}_2(r^{(2)}, r'') + \alpha^2 \widetilde{M}_3(r^{(2)}, r'')\Bigr) \cdot \widetilde{z}_{\text{acc}}(r'').
$$

The verifier can evaluate the matrix factor at $(r^{(2)}, r'')$, **but cannot evaluate $\widetilde{z}_{\text{acc}}(r'')$ directly because the witness half $\omega_{\text{acc}}$ is private!** That is where our folded commitment $C_{\text{acc}}$ completes the proof.

<a id="commitments-by-hand"></a>

### Step 2: Opening the folded commitment via an Inner Product Argument (IPA)

Because $z_{\text{acc}} = (\omega_{\text{acc}}, \mathrm{io}_{\text{acc}})$ splits cleanly on the top bit $Y_3$ ($\widetilde{eq}((y_1, y_2, y_3), (Y_1, Y_2, Y_3)) = \widetilde{eq}_2((y_1, y_2), (Y_1, Y_2)) \cdot ((1 - y_3)(1 - Y_3) + y_3 Y_3)$), we have

$$
\widetilde{z}_{\text{acc}}(r''_1, r''_2, r''_3) = (1 - r''_3) \cdot \widetilde{\omega}_{\text{acc}}(r''_1, r''_2) + r''_3 \cdot \widetilde{\mathrm{io}}_{\text{acc}}(r''_1, r''_2).
$$

The verifier already knows $\mathrm{io}_{\text{acc}} = (71, 8, 10, 46)$ and computes $\widetilde{\mathrm{io}}_{\text{acc}}(77, 5)$ directly. All the prover must prove is the single scalar

$$
e := \widetilde{\omega}_{\text{acc}}(77, 5) = \langle \omega_{\text{acc}}, q \rangle,
$$

where $q \in \mathbb{F}_{101}^4$ is the public Lagrange-basis vector $q_{y_1 + 2 y_2} := \widetilde{eq}_2((y_1, y_2), (77, 5))$:

```python
# Verifier computes public Lagrange basis q at (r''_1, r''_2) = (77, 5); Prover sends claimed e = <w_acc, q>
eq1 = lambda a, b: (1 - a) * (1 - b) + a * b
q_vec = vector(k, [eq1(b1, r_in[0]) * eq1(b2, r_in[1]) for b2 in [0,1] for b1 in [0,1]])
e = w_acc.dot_product(q_vec)

(q_vec, e)
```

```text
((1, 96, 24, 82), 2)
```

The prover must convince the verifier that the **same** secret vector $\omega_{\text{acc}} \in \mathbb{F}_{101}^4$ satisfies two inner products simultaneously:

$$
C_{\text{acc}} = \langle \omega_{\text{acc}}, G \rangle \qquad \text{and} \qquad e = \langle \omega_{\text{acc}}, q \rangle.
$$

An Inner Product Argument (IPA) proves both in $\log_2 4 = 2$ halving rounds ($4 \to 2 \to 1$), using the exact same folding principle as HyperNova.

#### IPA Round 1 (length 4 to 2)

Split $\omega_{\text{acc}} = (\omega_L, \omega_R)$, $G = (G_L, G_R)$, and $q = (q_L, q_R)$ into left and right halves of length $2$. The prover sends the cross-terms

$$
\begin{aligned}
L_{1,C} &= \langle \omega_L, G_R \rangle, & L_{1,e} &= \langle \omega_L, q_R \rangle, \\
R_{1,C} &= \langle \omega_R, G_L \rangle, & R_{1,e} &= \langle \omega_R, q_L \rangle.
\end{aligned}
$$

The verifier replies with a nonzero challenge $u_1 = 17$ ($u_1^{-1} = 6 \bmod 101$), and both sides fold to length $2$:

$$
\begin{aligned}
\omega^{(1)} &= u_1 \omega_L + u_1^{-1} \omega_R, & G^{(1)} &= u_1^{-1} G_L + u_1 G_R, & q^{(1)} &= u_1^{-1} q_L + u_1 q_R, \\
C^{(1)} &= u_1^2 L_{1,C} + C_{\text{acc}} + u_1^{-2} R_{1,C}, & e^{(1)} &= u_1^2 L_{1,e} + e + u_1^{-2} R_{1,e}.
\end{aligned}
$$

Expanding $\langle u_1 \omega_L + u_1^{-1} \omega_R,\; u_1^{-1} G_L + u_1 G_R \rangle$ cancels $u_1 \cdot u_1^{-1} = 1$ on the diagonal ($\langle \omega_L, G_L \rangle + \langle \omega_R, G_R \rangle = C_{\text{acc}}$) and leaves exactly $u_1^2 L_{1,C} + u_1^{-2} R_{1,C}$ on the cross-terms (and identically for $e^{(1)}$).

```python
# Prover sends IPA Round 1 cross-terms; Verifier samples u1 = 17 and folds (C_acc, e) -> (C_1, e_1)
L1_C, L1_e = msm(w_acc[:2], G_pts[2:]), w_acc[:2].dot_product(q_vec[2:])
R1_C, R1_e = msm(w_acc[2:], G_pts[:2]), w_acc[2:].dot_product(q_vec[:2])

u1 = k(17)
u1_inv = u1^(-1)

w_1 = u1 * w_acc[:2] + u1_inv * w_acc[2:]
G_1 = [Integer(u1_inv) * A + Integer(u1) * B for A, B in zip(G_pts[:2], G_pts[2:])]
q_1 = u1_inv * q_vec[:2] + u1 * q_vec[2:]

C_1 = Integer(u1^2) * L1_C + C_acc + Integer(u1_inv^2) * R1_C
e_1 = u1^2 * L1_e + e + u1_inv^2 * R1_e

((L1_C, L1_e), (R1_C, R1_e), C_1, e_1, msm(w_1, G_1) == C_1 and w_1.dot_product(q_1) == e_1)
```

```text
(((69 : 55 : 1), 4), ((79 : 45 : 1), 12), (65 : 32 : 1), 75, True)
```

#### IPA Round 2 (length 2 to 1) and final check

Repeating the exact same halving with $u_2 = 42$ ($u_2^{-1} = 89 \bmod 101$) reduces the witness to a **single scalar** $w_{\text{final}} = 60$. The prover sends $w_{\text{final}}$, and the verifier checks both length-$1$ equations directly:

$$
w_{\text{final}} \cdot G_{\text{final}} \stackrel{?}{=} C_{\text{final}} \qquad \text{and} \qquad w_{\text{final}} \cdot q_{\text{final}} \stackrel{?}{=} e_{\text{final}}.
$$

```python
# IPA Round 2 (length 2 -> 1) with u2 = 42
L2_C, L2_e = Integer(w_1[0]) * G_1[1], w_1[0] * q_1[1]
R2_C, R2_e = Integer(w_1[1]) * G_1[0], w_1[1] * q_1[0]

u2 = k(42)
u2_inv = u2^(-1)

w_final = u2 * w_1[0] + u2_inv * w_1[1]
G_final = Integer(u2_inv) * G_1[0] + Integer(u2) * G_1[1]
q_final = u2_inv * q_1[0] + u2 * q_1[1]

C_final = Integer(u2^2) * L2_C + C_1 + Integer(u2_inv^2) * R2_C
e_final = u2^2 * L2_e + e_1 + u2_inv^2 * R2_e

# Verifier checks the single scalar w_final against both C_final and e_final
ipa_ok = (Integer(w_final) * G_final == C_final and w_final * q_final == e_final)
(w_final, G_final, q_final, C_final, e_final, ipa_ok)
```

```text
(60, (62 : 71 : 1), 2, (58 : 25 : 1), 19, True)
```

### Step 3: Closing the final sum-check

Now that the verifier trusts $e = \widetilde{\omega}_{\text{acc}}(77, 5) = 2$ without ever seeing $\omega^{(1)}, \omega^{(2)},$ or $\omega_{\text{acc}}$, the verifier computes $\widetilde{\mathrm{io}}_{\text{acc}}(77, 5) = 3$, reconstructs $\widetilde{z}_{\text{acc}}(77, 5, 30) = (1 - 30) \cdot 2 + 30 \cdot 3 = 32 \pmod{101}$, and finishes the final check of Round 3:

```python
# Verifier reconstructs z_acc(77, 5, 30) from verified e and public io_acc, then checks q3(30)
io_eval = io_acc.dot_product(q_vec)
z_eval = (1 - r_in[2]) * e + r_in[2] * io_eval
M_eval = M_batched(y11=r_in[0], y22=r_in[1], y33=r_in[2])

(z_eval, M_eval * z_eval, q3(y33=r_in[2]), M_eval * z_eval == q3(y33=r_in[2]))
```

```text
(32, -48, -48, True)
```

> **Practical notes on commitments in HyperNova:**
> 1. **Zero knowledge (hiding):** to hide $\omega$ from the verifier, each commitment includes a random blinding term $r \cdot H$ ($C(\omega; r) = \langle \omega, G \rangle + r \cdot H$), and the prover folds blinding scalars linearly as $r_{\text{acc}} = r^{(1)} + \rho \cdot r^{(2)}$.
> 2. **Compressing $(L_C, L_e)$:** in production IPA (Bulletproofs / Halo), the verifier supplies a random generator $U$ so $C$ and $e$ combine into one point $P = C + e \cdot U$, letting each round transmit just two curve points $(L, R)$.
> 3. **Pluggable backends:** nothing in HyperNova's folding step is tied to IPA. Any additively homomorphic multilinear commitment scheme (IPA, Hyrax, multilinear KZG, Dory, or lattice-based commitments) plugs into the exact same $C_{\text{acc}} = C^{(1)} + \rho \cdot C^{(2)}$ folding rule.

## The Domino Effect and Cost Summary

Watch how every check cascades backwards from the single final IPA opening all the way to Iteration 1:

$$
\begin{aligned}
\text{IPA opening of } C_{\text{acc}} \text{ at } (r''_1, r''_2)
&\overset{\text{w.h.p.}}{\Longrightarrow} \text{final inner sum-check validates } v'_i = \sigma_i + \rho \theta_i \\
&\overset{\text{w.h.p.}}{\Longrightarrow} \sigma_i = H_i(r^{(2)}) \text{ and } \theta_i = \sum_y \widetilde{M}_i(r^{(2)}, y)\widetilde{z}^{(2)}(y) \\
&\overset{\text{w.h.p.}}{\Longrightarrow} \text{Iteration 2's outer sum-check validates } \sum_{x} g(x) = \sum_{j=1}^3 \gamma^j v_j \\
&\overset{\text{w.h.p.}}{\Longrightarrow} \text{both } R_{\text{acc}}^{(1)} \in \mathcal{R}_{\text{LCCCS}} \text{ and } R^{(2)} \in \mathcal{R}_{\text{CCCS}} \text{ are valid} \\
&\overset{\text{w.h.p.}}{\Longrightarrow} R^{(1)} \in \mathcal{R}_{\text{CCCS}} \text{ is valid (and by induction, all } N \text{ iterations!).}
\end{aligned}
$$

At each iteration $k$, the random point $r^{(k)} \in \mathbb{F}^{\log m}$ generated by the outer sum-check propagates into the next accumulator $R_{\text{acc}}^{(k)}$; that chain of challenges is the glue making the domino effect sound.

| Phase | Frequency (for $N$ steps) | Sum-check rounds | Commitment work |
| --- | --- | --- | --- |
| **Folding step** (`LCCCS + CCCS -> LCCCS`) | $N$ times (once per step) | $\log m$ outer rounds only | $1$ scalar mul + $1$ point addition ($C_{\text{acc}} + \rho C_{\text{new}}$) |
| **Final decider** (`Verify LCCCS`) | **Once** (at the very end) | $\log n$ batched inner rounds | **1** PCS opening of $C_{\text{acc}}$ |

We folded two Fibonacci iterations, folded their Pedersen commitments linearly with zero intermediate openings, and verified the entire computation with a single final inner sum-check and a single IPA opening.

Thanks for reading!
