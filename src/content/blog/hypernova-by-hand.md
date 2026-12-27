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

In [part 1: SuperSpartan by Hand](/blog/superspartan-by-hand), we proved a single iteration of a Fibonacci step function using two linked sum-checks: an **outer sum-check** ($\log m$ rounds) that collapses $m$ row constraints into three linear claims $(r,\; \{T_1, T_2, T_3\})$ where $T_j = \sum_{y \in \{0,1\}^{\log n}} \widetilde{M}_j(r, y) \cdot \widetilde{z}(y)$, followed by a **batched inner sum-check** ($\log n$ rounds) and a polynomial commitment opening.

Now suppose you want to prove $N$ consecutive steps of that machine (Incrementally Verifiable Computation, IVC) without running $N$ inner sum-checks and $N$ expensive commitment openings. A natural idea is **folding**: combine two instances into a single instance whose validity implies both original instances were valid, and pay for full verification only once at the end.

The catch is that you cannot fold two CCS instances linearly right away. Taking a random linear combination $z^{(1)} + \rho \cdot z^{(2)}$ inside a quadratic product $(M_1 z) \circ (M_2 z)$ produces unwanted cross-terms $(M_1 z^{(1)}) \circ (M_2 z^{(2)})$ (Nova absorbs these with an error vector $E$ and extra commitments, which grows costly for higher-degree CCS).

> **The core idea of HyperNova:** Instead of folding nonlinear CCS constraints directly, use the outer sum-check to reduce them to **purely linear** inner-product claims, packaged into an accumulated **Linearised Committed CCS (LCCCS)** instance. At each step, fold the next incoming **Committed CCS (CCCS)** instance into the running accumulator using a single outer sum-check and one linear commitment update $C_{\text{acc}} \leftarrow C_{\text{acc}} + \rho \cdot C_{\text{new}}$, with zero cross-terms, no error vector, no inner sum-check, and no commitment opening. Run the inner sum-check and open the commitment **only once** at the very end.

## CCCS and LCCCS

Recall from Part 1 that a CCS structure $s = ([M_1, \dots, M_t], [S_1, \dots, S_q], [c_1, \dots, c_q])$ with $m \times n$ matrices defines a relation on $z = (\omega, \mathrm{io}) \in \mathbb{F}^n$, where $\omega$ is the private witness and $\mathrm{io} = (\mathrm{x}, 1)$ holds the public inputs together with a trailing constant $1$:

$$
\forall x \in \{0,1\}^{\log m}, \qquad \sum_{i=1}^{q} c_i \cdot \prod_{j \in S_i} \left(\sum_{y \in \{0,1\}^{\log n}} \widetilde{M}_j(x, y) \cdot \widetilde{z}(y)\right) = 0.
$$

To fold CCS instances cleanly while keeping $\omega$ hidden, HyperNova defines two committed relations (note that the HyperNova paper writes the scalar $u$ separately from $\mathrm{x}$ as $(C, u, \mathrm{x}, \dots)$; below we keep $\mathrm{io} = (\mathrm{x}, u)$ grouped so $z = (\omega, \mathrm{io})$ splits into two clean halves):

1. **Committed CCS ($\mathcal{R}_{\text{CCCS}}$):** a standard CCS instance $(C, \mathrm{io})$ paired with a private witness $\omega$ such that $C = \mathsf{Commit}(\omega)$, $\mathrm{io} = (\mathrm{x}, 1)$ ends in $u = 1$, and $z = (\omega, \mathrm{io})$ satisfies the CCS equation above.
2. **Linearised Committed CCS ($\mathcal{R}_{\text{LCCCS}}$):** a running accumulator $(C, \mathrm{io}, r, \{v_1, \dots, v_t\})$ with $\mathrm{io} = (\mathrm{x}, u)$ paired with a private witness $\omega$ such that $C = \mathsf{Commit}(\omega)$ and, for every $j \in \{1, \dots, t\}$,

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
- **Iteration 2:** takes Iteration 1's shifted state $(x_1, x, y_1, y) = (1, 1, 3, 6)$ as its inputs, yielding $(x, y, t) = (2, 18, 36)$ and $z^{(2)} = (1, 1, 2, 3, 6, 18, 36, 1)$.

In a full IVC system, an augmented step circuit also enforces that step $i$'s inputs match step $i - 1$'s outputs and executes the folding verifier in-circuit; here we isolate the folding scheme itself so every polynomial and group element stays visible by hand.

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
R = PolynomialRing(k, 5, "X1, X2, Y1, Y2, Y3")
X1, X2, Y1, Y2, Y3 = R.gens()

def bits(d):
    return [tuple((i >> j) & 1 for j in range(d)) for i in range(2^d)]

def eq(a, b):
    res = k(1)
    for ai, bi in zip(a, b):
        res *= (1 - ai) * (1 - bi) + ai * bi
    return res

M1 = Matrix(k, [
    [1, 1, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 1, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
])
M2 = Matrix(k, [
    [0, 0, 0, 0, 0, 0, 0, 1],
    [0, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
])
M3 = Matrix(k, [
    [0, 0, 1, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
])

def mle_matrix(M):
    return sum(
        M[r][c] * eq(x, (X1, X2)) * eq(y, (Y1, Y2, Y3))
        for r, x in enumerate(bits(2))
        for c, y in enumerate(bits(3))
        if M[r][c] != 0
    )

def mle_vec(z):
    return sum(z[c] * eq(y, (Y1, Y2, Y3)) for c, y in enumerate(bits(3)))

def eval_H(M_mle, z_mle):
    return sum(
        M_mle(Y1=b1, Y2=b2, Y3=b3) * z_mle(Y1=b1, Y2=b2, Y3=b3)
        for b1, b2, b3 in bits(3)
    )

M_mles = [mle_matrix(M) for M in (M1, M2, M3)]
```

```python
# Elliptic curve of prime order 101 matching our scalar field GF(101)
E = EllipticCurve(GF(89), [1, 9])
G_pts = [E(0, 3), E(1, 10), E(3, 22), E(5, 36)]

def msm(scalars, bases):
    # Lift GF(101) scalars to ZZ for elliptic-curve scalar multiplication
    return sum((Integer(s) * B for s, B in zip(scalars, bases)), E(0))

# Two Fibonacci iterations split into private witness w (Y3=0) and public io (Y3=1, ending in u=1)
w1, io1 = vector(k, [0, 1, 1, 2]), vector(k, [3, 6, 6, 1])
w2, io2 = vector(k, [1, 1, 2, 3]), vector(k, [6, 18, 36, 1])
z1 = vector(k, list(w1) + list(io1))
z2 = vector(k, list(w2) + list(io2))
z1_mle, z2_mle = mle_vec(z1), mle_vec(z2)

# Prover commits to each private witness
C1, C2 = msm(w1, G_pts), msm(w2, G_pts)
print(f"|E(F_89)| = {E.order()}")
print(f"C1 = {C1}")
print(f"C2 = {C2}")
```

```text
|E(F_89)| = 101
C1 = (73 : 13 : 1)
C2 = (32 : 71 : 1)
```

## Iteration 1 (Base Case: CCCS to LCCCS)

In the first iteration, the accumulator is empty ($R_{\text{acc}}^{(0)} = \bot$), so Iteration 1 is simply SuperSpartan's outer sum-check on $R^{(1)} = (C^{(1)}, \mathrm{io}^{(1)})$, stopped halfway before the inner sum-check.

Writing $H_i(X) := \sum_{y \in \{0,1\}^3} \widetilde{M}_i(X, y)\widetilde{z}^{(1)}(y)$ for each $i \in \{1, 2, 3\}$, the CCS constraint is $G^{(1)}(x) = 0$ for all $x \in \{0,1\}^2$, where

$$
G^{(1)}(X) := H_1(X) \cdot H_2(X) - H_3(X).
$$

The verifier samples $\beta^{(1)} = (91, 30)$ (pinned here so the walkthrough stays reproducible; in interactive mode you can change any challenge and re-run) and runs the 2-round outer sum-check on $Q^{(1)}(X) := G^{(1)}(X) \cdot \widetilde{eq}(\beta^{(1)}, X)$ (individual degree $\le 3$).

```python
# Prover builds G^(1) and Q^(1); Verifier samples beta^(1) = (91, 30)
H1 = [eval_H(M, z1_mle) for M in M_mles]
G_poly1 = H1[0] * H1[1] - H1[2]

beta1 = (k(91), k(30))
Q_poly1 = G_poly1 * eq(beta1, (X1, X2))

# Round 1: Prover sends s1(X1); Verifier checks sum == 0 and deg <= 3, samples r1_1 = 95
s1 = sum(Q_poly1(X2=a2) for a2 in [0, 1])
r1 = (k(95), k(70))
assert s1(X1=0) + s1(X1=1) == 0 and s1.degree(X1) <= 3

# Round 2: Prover sends s2(X2); Verifier checks sum == s1(95) and deg <= 3, samples r1_2 = 70
s2 = Q_poly1(X1=r1[0])
assert s2(X2=0) + s2(X2=1) == s1(X1=r1[0]) and s2.degree(X2) <= 3

print(f"s1(X1) = {s1}")
print(f"s2(X2) = {s2}")
print("Round 1 & 2 checks passed.")
```

```text
s1(X1) = -37*X1^3 - 35*X1^2 - 29*X1
s2(X2) = 13*X2^3 + 7*X2^2 - 27*X2 - 28
Round 1 & 2 checks passed.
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
v = [k(H(X1=r1[0], X2=r1[1])) for H in H1]

# Verifier checks outer sum-check against s2(70)
assert k(s2(X2=r1[1])) == (v[0] * v[1] - v[2]) * eq(beta1, r1)
print(f"v = {v}")
print("Outer sum-check verified.")
```

```text
v = [37, 53, 93]
Outer sum-check verified.
```

Here is where HyperNova diverges from SuperSpartan: **we stop here.** Instead of running a 3-round inner sum-check to verify $(v_1, v_2, v_3)$, we package those unverified claims into our first accumulated LCCCS instance:

$$
R_{\text{acc}}^{(1)} = \bigl(C^{(1)},\; \mathrm{io}^{(1)},\; r^{(1)} = (95, 70),\; \{v_1, v_2, v_3\}\bigr) \in \mathcal{R}_{\text{LCCCS}} \qquad (\text{with } u^{(1)} = 1 \text{ inside } \mathrm{io}^{(1)}).
$$

Checking $R_{\text{acc}}^{(1)}$ later will prove that $(v_1, v_2, v_3)$ were honest, which by the check above proves that Iteration 1's CCS relation held.

## Iteration 2 (Multi-Folding: LCCCS + CCCS to LCCCS)

Now Iteration 2 arrives as a fresh CCCS instance $R^{(2)} = (C^{(2)}, \mathrm{io}^{(2)})$ with witness $\omega^{(2)}$, and we want to fold $R_{\text{acc}}^{(1)} \in \mathcal{R}_{\text{LCCCS}}$ and $R^{(2)} \in \mathcal{R}_{\text{CCCS}}$ into a single $R_{\text{acc}}^{(2)} \in \mathcal{R}_{\text{LCCCS}}$.

### Rewriting LCCCS claims onto the same hypercube

At first glance, it might seem strange to run another sum-check on $R_{\text{acc}}^{(1)}$ when we already reduced it to $(v_1, v_2, v_3)$ at $r^{(1)}$. The reason is geometric: to fold two linear claims into a single $\widetilde{M}_j(r, \cdot)$ inner product, both instances must be evaluated at the **same row point**. Right now $R_{\text{acc}}^{(1)}$ lives at the old point $r^{(1)} = (95, 70)$, while $R^{(2)}$ has not been reduced to a point at all.

Running one batched outer sum-check over both instances solves both jobs at once: it **moves** $R_{\text{acc}}^{(1)}$'s claims from $r^{(1)}$ to a fresh shared point $r^{(2)}$, while simultaneously **linearizing** $R^{(2)}$ at that exact same $r^{(2)}$.

To put $R_{\text{acc}}^{(1)}$'s evaluation claims $v_j = H_j(r^{(1)})$ on the same Boolean hypercube $\{0,1\}^2$ as $R^{(2)}$'s zero-check, we use **Lemma 6 of HyperNova**: because each $H_j(X) = \sum_{y \in \{0,1\}^3} \widetilde{M}_j(X, y) \cdot \widetilde{z}^{(1)}(y)$ is already multilinear in $X = (X_1, X_2)$, it equals its own multilinear extension:

$$
H_j(r^{(1)}) = \sum_{x \in \{0,1\}^2} \widetilde{eq}(r^{(1)}, x) \cdot H_j(x).
$$

Defining $L_j(X) := \widetilde{eq}(r^{(1)}, X) \cdot H_j(X)$ (individual degree $\le 2$), each LCCCS claim $v_j = H_j(r^{(1)})$ becomes a sum over $\{0,1\}^2$, matching the incoming CCCS zero-check $0 = \sum_{x \in \{0,1\}^2} Q^{(2)}(x)$ where $Q^{(2)}(X) := \widetilde{eq}(\beta^{(2)}, X) \cdot G^{(2)}(X)$ (individual degree $\le 3$).

```python
# Rewrite the three LCCCS claims v_j = H_j(r^(1)) as hypercube sums over {0,1}^2
L = [eq(r1, (X1, X2)) * H for H in H1]

# Sanity check: Lemma 6 identity holds for all three claims
assert [k(sum(Lj(X1=a1, X2=a2) for a1, a2 in bits(2))) for Lj in L] == v
print("Lemma 6 hypercube sums match v:", v)
```

```text
Lemma 6 hypercube sums match v: [37, 53, 93]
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
H2 = [eval_H(M, z2_mle) for M in M_mles]
G_poly2 = H2[0] * H2[1] - H2[2]
Q_poly2 = G_poly2 * eq(beta2, (X1, X2))

g_lcccs = sum(gamma^(j + 1) * Lj for j, Lj in enumerate(L))
g = g_lcccs + gamma^4 * Q_poly2
target_g = sum(gamma^(j + 1) * vj for j, vj in enumerate(v))

assert k(sum(g(X1=a1, X2=a2) for a1, a2 in bits(2))) == target_g
print(f"target_g = {target_g} (hypercube sum verified)")
```

```text
target_g = 30 (hypercube sum verified)
```

#### Combined outer sum-check (Rounds 1 and 2)

Prover and verifier now run one 2-round sum-check on $\sum_{x \in \{0,1\}^2} g(x) = 30$, producing a fresh random row point $r^{(2)} = (64, 67)$:

```python
# Round 1: Prover sends s'_1(X1); Verifier checks sum == target_g and deg <= 3, samples r2_1 = 64
sp1 = sum(g(X2=a2) for a2 in [0, 1])
r2 = (k(64), k(67))
assert k(sp1(X1=0) + sp1(X1=1)) == target_g and sp1.degree(X1) <= 3

# Round 2: Prover sends s'_2(X2); Verifier checks sum == s'_1(64) and deg <= 3, samples r2_2 = 67
sp2 = g(X1=r2[0])
assert sp2(X2=0) + sp2(X2=1) == sp1(X1=r2[0]) and sp2.degree(X2) <= 3

print(f"s'_1(X1) = {sp1}")
print(f"s'_2(X2) = {sp2}")
print("Combined outer Round 1 & 2 checks passed.")
```

```text
s'_1(X1) = -37*X1^3 - 11*X1^2 + 19*X1 - 21
s'_2(X2) = -X2^3 - 22*X2^2 - 28*X2 - 36
Combined outer Round 1 & 2 checks passed.
```

> **Try breaking it (catching a bad incoming witness):** If a cheating prover corrupts Iteration 2's output from $t = 36$ to $37$ in `z2_bad`, the $\gamma^4 Q^{(2)}$ term no longer sums to $0$, so Round 1's sum check `sp1_bad(0) + sp1_bad(1) == 30` fails immediately with `70 != 30` ($70 \equiv -31 \pmod{101}$).

```python
# Cheating prover corrupts t=36 -> 37 in Iteration 2 (leaves honest state untouched)
z2_bad = vector(k, [1, 1, 2, 3, 6, 18, 37, 1])
H2_bad = [eval_H(M, mle_vec(z2_bad)) for M in M_mles]
G2_bad = H2_bad[0] * H2_bad[1] - H2_bad[2]
g_bad = g_lcccs + gamma^4 * G2_bad * eq(beta2, (X1, X2))
sp1_bad = sum(g_bad(X2=a2) for a2 in [0, 1])

bad_sum = k(sp1_bad(X1=0) + sp1_bad(X1=1))
print(f"Round 1 sum (cheating) = {bad_sum}  (expected {target_g})")
print(f"Verifier accepts? {bad_sum == target_g}")
```

```text
Round 1 sum (cheating) = 70  (expected 30)
Verifier accepts? False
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
# Prover sends sigmas (from z1) and thetas (from z2) at r^(2) = (64, 67)
sigmas = [k(H(X1=r2[0], X2=r2[1])) for H in H1]
thetas = [k(H(X1=r2[0], X2=r2[1])) for H in H2]

# Verifier checks s'_2(67) == g(64, 67) using the claimed sigmas and thetas
rhs_iter2 = (
    sum(gamma^(j + 1) * sj for j, sj in enumerate(sigmas)) * eq(r1, r2)
    + gamma^4 * (thetas[0] * thetas[1] - thetas[2]) * eq(beta2, r2)
)
assert k(sp2(X2=r2[1])) == rhs_iter2
print(f"sigmas = {sigmas}")
print(f"thetas = {thetas}")
print("Iteration 2 outer check verified.")
```

```text
sigmas = [92, 78, 49]
thetas = [83, 45, 3]
Iteration 2 outer check verified.
```

Now both instances meet at the same row point $r^{(2)}$ and share the same matrices $\widetilde{M}_i$. **After** receiving $(\sigma_1, \sigma_2, \sigma_3)$ and $(\theta_1, \theta_2, \theta_3)$, the verifier samples a random folding challenge $\rho = 45$ and merges both instances linearly:

$$
\begin{aligned}
C_{\text{acc}} &= C^{(1)} + \rho \cdot C^{(2)}, & \mathrm{io}_{\text{acc}} &= \mathrm{io}^{(1)} + \rho \cdot \mathrm{io}^{(2)} \quad (\text{so } u_{\text{acc}} = 1 + \rho), \\
v'_i &= \sigma_i + \rho \cdot \theta_i = \sum_{y \in \{0,1\}^3} \widetilde{M}_i(r^{(2)}, y) \cdot \bigl(\widetilde{z}^{(1)}(y) + \rho \cdot \widetilde{z}^{(2)}(y)\bigr),
\end{aligned}
$$

while the prover privately folds the witness $\omega_{\text{acc}} = \omega^{(1)} + \rho \cdot \omega^{(2)}$. Because $\rho$ is chosen *after* the prover commits to $\sigma_i$ and $\theta_i$, a cheating prover who lied about either tuple (for instance, shifting error between them so the outer check still passed) can only make $v'_i = \sigma_i + \rho \theta_i$ agree with the true folded inner product with probability $1/|\mathbb{F}|$.

```python
# Verifier samples folding challenge rho = 45 and folds public instance + commitment
rho = k(45)
C_acc = C1 + Integer(rho) * C2
io_acc = io1 + rho * io2
u_acc = io_acc[3]
v_acc = [s + rho * t for s, t in zip(sigmas, thetas)]

# Prover folds private witness; by additive homomorphism, Commit(w_acc) == C_acc
w_acc = w1 + rho * w2
assert C_acc == msm(w_acc, G_pts)
print(f"C_acc  = {C_acc}  (matches Commit(w_acc))")
print(f"io_acc = {io_acc}  (u_acc = {u_acc})")
print(f"v_acc  = {v_acc}")
```

```text
C_acc  = (35 : 33 : 1)  (matches Commit(w_acc))
io_acc = (71, 8, 10, 46)  (u_acc = 46)
v_acc  = [90, 83, 83]
```

Look at what just happened: we folded Iteration 1 and Iteration 2 into one LCCCS accumulator $R_{\text{acc}}^{(2)} = (C_{\text{acc}}, \mathrm{io}_{\text{acc}}, r^{(2)}, \{v'_1, v'_2, v'_3\})$ with **one curve scalar multiplication, zero inner sum-checks, and zero commitment openings**. If we had $1{,}000$ Fibonacci iterations, we would simply repeat this exact folding step $998$ more times.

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
v_target = sum(alpha^j * vj for j, vj in enumerate(v_acc))

M_batched = sum(alpha^j * M(X1=r2[0], X2=r2[1]) for j, M in enumerate(M_mles))
z_acc_mle = z1_mle + rho * z2_mle
inner_poly = M_batched * z_acc_mle

assert k(sum(inner_poly(Y1=b1, Y2=b2, Y3=b3) for b1, b2, b3 in bits(3))) == v_target
print(f"v_target = {v_target} (hypercube sum verified)")
```

```text
v_target = 17 (hypercube sum verified)
```

Now run the 3 rounds over $Y_1, Y_2, Y_3$ with challenges $r'' = (77, 5, 30)$, checking both the round sum and $\deg(q_j) \le 2$ at every round:

```python
r_in = (k(77), k(5), k(30))

# Round 1 (free variable Y1)
q1 = sum(inner_poly(Y2=b2, Y3=b3) for b2, b3 in bits(2))
assert k(q1(Y1=0) + q1(Y1=1)) == v_target and q1.degree(Y1) <= 2

# Round 2 (Y1 = 77, free variable Y2)
q2 = sum(inner_poly(Y1=r_in[0], Y3=b3) for b3 in [0, 1])
assert q2(Y2=0) + q2(Y2=1) == q1(Y1=r_in[0]) and q2.degree(Y2) <= 2

# Round 3 (Y1 = 77, Y2 = 5, free variable Y3)
q3 = inner_poly(Y1=r_in[0], Y2=r_in[1])
assert q3(Y3=0) + q3(Y3=1) == q2(Y2=r_in[1]) and q3.degree(Y3) <= 2

print(f"q1(Y1) = {q1}")
print(f"q2(Y2) = {q2}")
print(f"q3(Y3) = {q3}")
print("All 3 inner sum-check rounds passed.")
```

```text
q1(Y1) = 32*Y1^2 - 28*Y1 - 44
q2(Y2) = -6*Y2^2 - 12*Y2 + 45
q3(Y3) = -35*Y3^2 + 19*Y3 - 24
All 3 inner sum-check rounds passed.
```

To close Round 3, the verifier must check

$$
q_3(r''_3) \stackrel{?}{=} \Bigl(\widetilde{M}_1(r^{(2)}, r'') + \alpha \widetilde{M}_2(r^{(2)}, r'') + \alpha^2 \widetilde{M}_3(r^{(2)}, r'')\Bigr) \cdot \widetilde{z}_{\text{acc}}(r'').
$$

The verifier can evaluate the matrix factor at $(r^{(2)}, r'')$, **but cannot evaluate $\widetilde{z}_{\text{acc}}(r'')$ directly because the witness half $\omega_{\text{acc}}$ is private.** That is where our folded commitment $C_{\text{acc}}$ completes the proof.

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
q_vec = vector(k, [eq(b, r_in[:2]) for b in bits(2)])
e = w_acc.dot_product(q_vec)
print(f"q = {q_vec}")
print(f"e = {e}")
```

```text
q = (1, 96, 24, 82)
e = 2
```

The prover must convince the verifier that the **same** secret vector $\omega_{\text{acc}} \in \mathbb{F}_{101}^4$ satisfies two inner products simultaneously:

$$
C_{\text{acc}} = \langle \omega_{\text{acc}}, G \rangle \qquad \text{and} \qquad e = \langle \omega_{\text{acc}}, q \rangle.
$$

An Inner Product Argument (IPA) proves both in $\log_2 4 = 2$ halving rounds ($4 \to 2 \to 1$), using the exact same folding principle as HyperNova.

#### IPA Round 1 (length 4 to 2)

Split $\omega_{\text{acc}} = (\omega_L, \omega_R)$, $G = (G_L, G_R)$, and $q = (q_L, q_R)$ into left and right halves of length $2$. To halve the vectors without losing the original inner products, we will scale $\omega$'s halves by $(u_1, u_1^{-1})$ and the public bases $(G, q)$ by the inverse pair $(u_1^{-1}, u_1)$. On the diagonal, $u_1 \cdot u_1^{-1} = 1$ cancels out and preserves $\langle \omega_L, G_L \rangle + \langle \omega_R, G_R \rangle = C_{\text{acc}}$, while the off-diagonal cross-terms land cleanly on $u_1^2$ and $u_1^{-2}$ (and identically for $e$).

Before learning $u_1$, the prover sends those four cross-terms:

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

```python
def ipa_fold(w, G, q, C, e, u):
    half = len(w) // 2
    wL, wR = w[:half], w[half:]
    GL, GR = G[:half], G[half:]
    qL, qR = q[:half], q[half:]

    # Prover sends cross-terms (L, R)
    L_C, L_e = msm(wL, GR), wL.dot_product(qR)
    R_C, R_e = msm(wR, GL), wR.dot_product(qL)

    # Prover and Verifier fold with challenge u
    u_inv = u^(-1)
    w_next = u * wL + u_inv * wR
    G_next = [Integer(u_inv) * A + Integer(u) * B for A, B in zip(GL, GR)]
    q_next = u_inv * qL + u * qR
    C_next = Integer(u^2) * L_C + C + Integer(u_inv^2) * R_C
    e_next = u^2 * L_e + e + u_inv^2 * R_e
    return (L_C, L_e), (R_C, R_e), w_next, G_next, q_next, C_next, e_next

# IPA Round 1 (length 4 -> 2) with u1 = 17
L1_pair, R1_pair, w_1, G_1, q_1, C_1, e_1 = ipa_fold(w_acc, G_pts, q_vec, C_acc, e, k(17))
assert msm(w_1, G_1) == C_1 and w_1.dot_product(q_1) == e_1
print(f"L1 = {L1_pair},  R1 = {R1_pair}")
print(f"C1 = {C_1},  e1 = {e_1}  (folded invariants verified)")
```

```text
L1 = ((69 : 55 : 1), 4),  R1 = ((79 : 45 : 1), 12)
C1 = (65 : 32 : 1),  e1 = 75  (folded invariants verified)
```

#### IPA Round 2 (length 2 to 1) and final check

Calling the exact same `ipa_fold` step with $u_2 = 42$ ($u_2^{-1} = 89 \bmod 101$) reduces the witness to a **single scalar** $w_{\text{final}} = 60$. The prover sends $w_{\text{final}}$, and the verifier checks both length-$1$ equations directly:

$$
w_{\text{final}} \cdot G_{\text{final}} \stackrel{?}{=} C_{\text{final}} \qquad \text{and} \qquad w_{\text{final}} \cdot q_{\text{final}} \stackrel{?}{=} e_{\text{final}}.
$$

```python
# IPA Round 2 (length 2 -> 1) with u2 = 42
L2_pair, R2_pair, w_2, G_2, q_2, C_final, e_final = ipa_fold(w_1, G_1, q_1, C_1, e_1, k(42))
w_final, G_final, q_final = w_2[0], G_2[0], q_2[0]

# Verifier checks the single scalar w_final against both C_final and e_final
assert Integer(w_final) * G_final == C_final and w_final * q_final == e_final
print(f"w_final = {w_final},  G_final = {G_final},  q_final = {q_final}")
print(f"C_final = {C_final},  e_final = {e_final}  (IPA opening verified)")
```

```text
w_final = 60,  G_final = (62 : 71 : 1),  q_final = 2
C_final = (58 : 25 : 1),  e_final = 19  (IPA opening verified)
```

### Step 3: Closing the final sum-check

Now that the verifier trusts $e = \widetilde{\omega}_{\text{acc}}(77, 5) = 2$ without ever seeing $\omega^{(1)}, \omega^{(2)},$ or $\omega_{\text{acc}}$, the verifier computes $\widetilde{\mathrm{io}}_{\text{acc}}(77, 5) = 3$, reconstructs $\widetilde{z}_{\text{acc}}(77, 5, 30) = (1 - 30) \cdot 2 + 30 \cdot 3 = 32 \pmod{101}$, and finishes the final check of Round 3:

```python
# Verifier reconstructs z_acc(77, 5, 30) from verified e and public io_acc, then checks q3(30)
io_eval = io_acc.dot_product(q_vec)
z_eval = (1 - r_in[2]) * e + r_in[2] * io_eval
M_eval = k(M_batched(Y1=r_in[0], Y2=r_in[1], Y3=r_in[2]))
q3_eval = k(q3(Y3=r_in[2]))

assert M_eval * z_eval == q3_eval
print(f"z_acc(77, 5, 30) = {z_eval}")
print(f"M_eval * z_eval  = {M_eval * z_eval} == q3(30) = {q3_eval}  (Decider verified!)")
```

```text
z_acc(77, 5, 30) = 32
M_eval * z_eval  = 53 == q3(30) = 53  (Decider verified!)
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
&\overset{\text{w.h.p.}}{\Longrightarrow} \text{final inner sum-check validates } v'_i = \sum_{y} \widetilde{M}_i(r^{(2)}, y)\widetilde{z}_{\text{acc}}(y) \\
&\overset{\text{w.h.p.}}{\Longrightarrow} \text{by random } \rho,\; \sigma_i = H_i(r^{(2)}) \text{ and } \theta_i = \sum_{y} \widetilde{M}_i(r^{(2)}, y)\widetilde{z}^{(2)}(y) \\
&\overset{\text{w.h.p.}}{\Longrightarrow} \text{Iteration 2's outer sum-check validates } \sum_{x} g(x) = \sum_{j=1}^3 \gamma^j v_j \\
&\overset{\text{w.h.p.}}{\Longrightarrow} \text{both } R_{\text{acc}}^{(1)} \in \mathcal{R}_{\text{LCCCS}} \text{ and } R^{(2)} \in \mathcal{R}_{\text{CCCS}} \text{ are valid} \\
&\overset{\text{w.h.p.}}{\Longrightarrow} R^{(1)} \in \mathcal{R}_{\text{CCCS}} \text{ is valid (and by induction, all } N \text{ iterations).}
\end{aligned}
$$

At each iteration $k$, the random point $r^{(k)} \in \mathbb{F}^{\log m}$ generated by the outer sum-check propagates into the next accumulator $R_{\text{acc}}^{(k)}$; that chain of challenges is the glue making the domino effect sound.

| Phase | Frequency (for $N$ steps) | Sum-check rounds | Commitment work |
| --- | --- | --- | --- |
| **Folding step** (`LCCCS + CCCS -> LCCCS`) | $N$ times (once per step) | $\log m$ outer rounds only | $1$ scalar mul + $1$ point addition ($C_{\text{acc}} + \rho C_{\text{new}}$) |
| **Final decider** (`Verify LCCCS`) | **Once** (at the very end) | $\log n$ batched inner rounds | **1** PCS opening of $C_{\text{acc}}$ |

Whether you run $2$ steps or $10^6$, the per-step cost stays fixed at one outer sum-check and one elliptic-curve scalar multiplication, while the expensive inner sum-check and commitment opening happen only once at the end. That is what makes HyperNova so effective as the engine behind IVC and zkVMs.

Thanks for reading!
