---
title: "SuperSpartan by Hand"
date: "2024-08-05"
summary: "A worked walkthrough of SuperSpartan's polynomial IOP for Customisable Constraint Systems (CCS), proving a Fibonacci-style relation step by step using the sum-check protocol and SageMath."
tags:
  - "Sum-Check"
  - "Zero-Knowledge Proofs"
  - "Folding Schemes"
series: "By Hand"
seriesPart: 1
originalUrl: "https://anoma.net/blog/superspartan-by-hand"
originalVenue: "Anoma Blog"
notebookUrl: "https://github.com/Acentelles/blogposts/tree/main/superspartan"
ipynbUrl: "/notebooks/superspartan-by-hand.ipynb"
interactive: true
draft: false
---

> *I'd like to thank Nicolas Mohnblatt for brainstorming, discussing and reviewing this article, and for his many shared insights. I'm also thankful to Srinath Setty, Jamie Gabbay and Apriori for their generous feedback.*
> *This article wouldn't have been possible without them. All mistakes are my own.*

This article was originally written as a SageMath Jupyter notebook, available [here](https://github.com/Acentelles/blogposts/tree/main/superspartan). You can run every code cell directly on this page via **Enable Interactive Mode** above, or download the updated `.ipynb` file.

## Introduction

The [sum-check protocol](https://dl.acm.org/doi/pdf/10.1145/146585.146605) is like one of those magic tricks that, even after you have seen how it works, still makes your mind do acrobatics every time you watch it applied.

Any polynomial identity over a Boolean hypercube can be transformed into an instance of sum-check, making the protocol surprisingly general. Since sum-check lies at the core of [HyperNova](https://eprint.iacr.org/2023/573.pdf)'s folding techniques, we first work through its details on a simpler case: proving a single [Customisable Constraint System (CCS)](https://eprint.iacr.org/2023/552.pdf) instance using SuperSpartan's polynomial IOP.

> **The two-stage mental map:** SuperSpartan verifies an $m \times n$ CCS constraint system in two linked sum-checks:
> 1. **Outer sum-check** ($\log m$ rounds): collapses all $m$ row constraints into a single check at a random row challenge $r \in \mathbb{F}^{\log m}$.
> 2. **Batched inner sum-check** ($\log n$ rounds): at $r$, the verifier would otherwise need to compute $O(n)$-sized matrix-vector products (and read a private witness $\omega$ it does not possess). Instead, the prover supplies the scalar products $T_1, \dots, T_t$ and proves all of them together in one batched sum-check over $\{0,1\}^{\log n}$.

## Transforming any zero-check into a sum-check

The goal of the sum-check protocol is to verify that an untrusted prover computed the following sum correctly, where $f \in \mathbb{F}[X_1, \dots, X_l]$ is a multivariate polynomial (not necessarily multilinear) with individual degree at most $d_j$ in each variable $X_j$:

$$
\begin{aligned}
T &= \sum_{x \in \{0,1\}^l} f(x) \\
&= \sum_{x_1 \in \{0,1\}} \sum_{x_2 \in \{0,1\}} \cdots \sum_{x_l \in \{0,1\}} f(x_1, x_2, \dots, x_l).
\end{aligned}
$$

After $l$ rounds (each checking both a sum identity and the degree bound $\deg \le d_j$), the protocol reduces the claim to a single evaluation check $f(r_1, \dots, r_l) = c$ at a random point $(r_1, \dots, r_l) \in \mathbb{F}^l$. By the [Schwartz-Zippel lemma](https://en.wikipedia.org/wiki/Schwartz%E2%80%93Zippel_lemma), if the verifier's checks pass, the original sum holds except with probability at most $\sum_{j=1}^l d_j / |\mathbb{F}|$.

Suppose we have a polynomial $f$ and a target polynomial $v$ encoding expected evaluations $v(x_i) = v_i$ on a subdomain $H$, and a prover wants to convince a verifier that $\forall x_i \in H,\; f(x_i) = v(x_i)$. Whenever every $v_i = 0$, this is called a **zero-check**. Any equality check $f(x_i) = v(x_i)$ reduces to a zero-check on $f(x) - v(x) = 0$.

For example, in vanilla [Plonk](https://eprint.iacr.org/2019/953.pdf), $f$ is a univariate polynomial encoding an execution trace and $H$ is a multiplicative subgroup of roots of unity (e.g. $H := \{\zeta^1, \zeta^2, \dots, \zeta^8\}$). In [HyperPlonk](https://eprint.iacr.org/2022/1355.pdf) and SuperSpartan, $H$ is the Boolean hypercube $\{0,1\}^l$ (all $2^l$ binary tuples of length $l$), and $f$ is a multivariate polynomial satisfying $\forall x \in \{0,1\}^l,\; f(x) = 0$. For $l = 3$,

$$
H := \{0,1\}^3 = \{(0,0,0), (0,0,1), (0,1,0), (0,1,1), (1,0,0), (1,0,1), (1,1,0), (1,1,1)\}.
$$

*To apply the sum-check protocol, we need a statement of the form $\sum_{x\in \{0,1\}^l} (\cdots) = 0$.*

Naively checking $\sum_{x \in \{0,1\}^l} f(x) = 0$ is **not** enough: cancellations can fool it. For example, $f((0,0,1)) = -1$, $f((0,1,0)) = 1$, and $f(x) = 0$ elsewhere sums to $0$ even though $f$ fails to vanish on two points.

To block cancellations, we introduce the multilinear equality polynomial:

$$
\widetilde{eq}(X_1, X_2) := \prod_{j=1}^l \bigl((1-X_{1,j})(1-X_{2,j}) + X_{1,j} X_{2,j}\bigr).
$$

On Boolean inputs $X_1, X_2 \in \{0,1\}^l$, $\widetilde{eq}(X_1, X_2)$ equals $1$ if $X_1 = X_2$ and $0$ otherwise.

> We place a tilde over a function $g$ to emphasize that $\widetilde{g}$ is a **multilinear** polynomial (individual degree at most $1$ in each variable).

Using $\widetilde{eq}$, define the conceptual polynomial

$$
h(X) := \sum_{x \in \{0,1\}^l} f(x) \cdot \widetilde{eq}(x, X).
$$

Two complementary perspectives explain why testing $h(\beta) = 0$ at a random point $\beta \in \mathbb{F}^l$ proves $\forall x \in \{0,1\}^l,\; f(x) = 0$:

1. **Uniqueness of multilinear extensions:** $h$ is multilinear in $l$ variables, so it has $2^l$ monomials and is uniquely determined by its $2^l$ values on $\{0,1\}^l$, where $h(x) = f(x)$. Thus $f$ vanishes on $\{0,1\}^l$ if and only if $h \equiv 0$ identically. By Schwartz-Zippel, $h(\beta) = 0$ at a random $\beta \in \mathbb{F}^l$ implies $h \equiv 0$ with high probability.
2. **Random linear combination:** evaluating $h(\beta) = \sum_{x \in \{0,1\}^l} f(x) \cdot \widetilde{eq}(x, \beta)$ takes a **random linear combination** of the $2^l$ constraint values $f(x)$ weighted by the Lagrange coefficients $w_x = \widetilde{eq}(x, \beta)$. If any $f(x) \neq 0$, a random choice of $\beta$ cancels it out with negligible probability.

In short,

$$
h(\beta) = 0 \overset{\text{w.h.p.}}{\Longrightarrow} h \equiv 0 \Longrightarrow \forall Y \in \{0,1\}^l,\; h(Y) = 0 \Longrightarrow \forall x\in \{0,1\}^l,\; f(x) = 0.
$$

And because $h(\beta) = \sum_{x \in \{0,1\}^l} f(x) \cdot \widetilde{eq}(x, \beta)$ is a sum over $\{0,1\}^l$, checking $h(\beta) = 0$ is an exact sum-check instance!

## Example: A Fibonacci relation

The following recurrence illustrates SuperSpartan's polynomial IOP for CCS as described in the [CCS paper](https://eprint.iacr.org/2023/552.pdf) and used inside [HyperNova](https://eprint.iacr.org/2023/573.pdf):

```rust
// i-th iteration
fibonacci(x_2, x_1, y_2, y_1) {
    x = x_1 + x_2 // Fibonacci
    y = y_1 * y_2 // Multiplicative Fibonacci
    t = x * y     // Fibonacci * (Multiplicative Fibonacci)
    (x, y, t)
}
```

> In [part 2: HyperNova by Hand](/blog/hypernova-by-hand), we fold multiple iterations of this step function using HyperNova.

For now, we prove a single iteration with inputs $x_2 = 0, x_1 = 1, y_2 = 2, y_1 = 3$ and outputs $x = 1, y = 6, t = 6$. First we *arithmetise* this computation.

### A CCS primer

[Customisable Constraint System (CCS)](https://eprint.iacr.org/2023/552.pdf) relations generalize [R1CS](https://learn.0xparc.org/materials/circom/additional-learning-resources/r1cs%20explainer/) (as well as Plonkish and AIR). A CCS relation $\mathcal{R}$ consists of:

- a *structure* $s := ([M_1, \dots, M_t], [S_1, \dots, S_q], [c_1, \dots, c_q])$, together with dimensions $m$ (rows/constraints) and $n$ (columns/variables) of the matrices $M_j \in \mathbb{F}^{m \times n}$,
- an *instance* consisting of public inputs $x \in \mathbb{F}^l$ and private witness $\omega \in \mathbb{F}^{n - l - 1}$,

satisfying

$$
\sum_{i=1}^{q} c_i \cdot \bigcirc_{j \in S_i} (M_j \cdot z) = \vec{0},
$$

where $z := (\omega, x, 1) \in \mathbb{F}^n$, $M_j \cdot z$ is matrix-vector multiplication, $\bigcirc$ (binary $\circ$) is the Hadamard (entrywise) product, and $\vec{0} \in \mathbb{F}^m$ is the all-zero vector of length $m$. Expanded,

$$
c_1 \cdot \overbrace{(M_{j_1} \cdot z \circ \cdots \circ M_{j_{|S_1|}} \cdot z)}^{j_a \in S_1} + \cdots + c_q \cdot \overbrace{(M_{j_1} \cdot z \circ \cdots \circ M_{j_{|S_q|}} \cdot z)}^{j_a \in S_q} = \vec{0}.
$$

In our Fibonacci example, $m = 4$, $n = 8$, $t = 3$ matrices ($M_1, M_2, M_3$), $q = 2$ terms with multisets $S_1 = \{1, 2\}$ and $S_2 = \{3\}$, and constants $c_1 = 1$, $c_2 = -1$.

### A Fibonacci CCS relation

With $z = (x_2, x_1, x, y_2, y_1, y, t, 1)^T$, our four rows encode:

- **Row 0** ($(x_1, x_2) = (0,0)$): $(x_2 + x_1) \cdot 1 - x = 0$
- **Row 1** ($(x_1, x_2) = (1,0)$): $y_1 \cdot y_2 - y = 0$
- **Row 2** ($(x_1, x_2) = (0,1)$): $x \cdot y - t = 0$
- **Row 3** ($(x_1, x_2) = (1,1)$): $0 \cdot 0 - 0 = 0$ (power-of-two padding)

Written in CCS form $c_1 \cdot (M_1 \cdot z \circ M_2 \cdot z) + c_2 \cdot (M_3 \cdot z) = \vec{0}$:

$$
\begin{aligned}
& \overbrace{1}^{c_1} \cdot \left(\overbrace{\begin{bmatrix}
1 & 1 & 0 & 0 & 0 & 0 & 0 & 0 \\
0 & 0 & 0 & 0 & 1 & 0 & 0 & 0 \\
0 & 0 & 1 & 0 & 0 & 0 & 0 & 0 \\
0 & 0 & 0 & 0 & 0 & 0 & 0 & 0
\end{bmatrix}}^{M_1}
\overbrace{\begin{bmatrix} x_2 \\ x_1 \\ x \\ y_2 \\ y_1 \\ y \\ t \\ 1 \end{bmatrix}}^z \circ
\overbrace{\begin{bmatrix}
0 & 0 & 0 & 0 & 0 & 0 & 0 & 1 \\
0 & 0 & 0 & 1 & 0 & 0 & 0 & 0 \\
0 & 0 & 0 & 0 & 0 & 1 & 0 & 0 \\
0 & 0 & 0 & 0 & 0 & 0 & 0 & 0
\end{bmatrix}}^{M_2}
\overbrace{\begin{bmatrix} x_2 \\ x_1 \\ x \\ y_2 \\ y_1 \\ y \\ t \\ 1 \end{bmatrix}}^z\right) \\
+& \overbrace{(-1)}^{c_2} \cdot \overbrace{\begin{bmatrix}
0 & 0 & 1 & 0 & 0 & 0 & 0 & 0 \\
0 & 0 & 0 & 0 & 0 & 1 & 0 & 0 \\
0 & 0 & 0 & 0 & 0 & 0 & 1 & 0 \\
0 & 0 & 0 & 0 & 0 & 0 & 0 & 0
\end{bmatrix}}^{M_3}
\overbrace{\begin{bmatrix} x_2 \\ x_1 \\ x \\ y_2 \\ y_1 \\ y \\ t \\ 1 \end{bmatrix}}^z
= \overbrace{\begin{bmatrix} 0 \\ 0 \\ 0 \\ 0 \end{bmatrix}}^{\vec{0}}.
\end{aligned}
$$

> Because sum-check runs over Boolean hypercubes, we pad the dimensions to powers of two: $m = 4 = 2^2$ constraints (rows) and $n = 8 = 2^3$ total entries in $z = (\omega, x, 1)$ (columns).

Let us set up our toy field $\mathbb{F}_{101}$ (real deployments use $|\mathbb{F}| \ge 2^{128}$ so the Schwartz-Zippel soundness error is negligible) and verify that `z1` satisfies this CCS relation.

```python
k = GF(101)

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

# First iteration: z = (w, x, 1)
w = []
x = [0, 1, 1, 2, 3, 6, 6]
z1 = vector(k, w + x + [1])

# Direct CCS relation check
assert 1 * (M1 * z1.column()).elementwise_product(M2 * z1.column()) - (M3 * z1.column()) == vector(k, [0, 0, 0, 0]).column()
print(f"CCS relation satisfied for m = {M1.nrows()}, n = {M1.ncols()}.")
```

```text
CCS relation satisfied for m = 4, n = 8.
```

### Transforming the CCS relation into a sum-check

Now that our dimensions are $m = 4 = 2^2$ ($s = \log m = 2$ row bits) and $n = 8 = 2^3$ ($s' = \log n = 3$ column bits), we construct a 5-variable polynomial ring over $\mathbb{F}_{101}$ with generators `(X1, X2, Y1, Y2, Y3)` matching $(X_1, X_2)$ for rows and $(Y_1, Y_2, Y_3)$ for columns, together with `bits(d)` (little-endian Boolean tuples indexed by $0, \dots, 2^d - 1$) and `eq(a, b)` for $\widetilde{eq}(a, b)$.

```python
R = PolynomialRing(k, 5, "X1, X2, Y1, Y2, Y3")
X1, X2, Y1, Y2, Y3 = R.gens()

def bits(d):
    return [tuple((i >> j) & 1 for j in range(d)) for i in range(2^d)]

def eq(a, b):
    res = k(1)
    for ai, bi in zip(a, b):
        res *= (1 - ai) * (1 - bi) + ai * bi
    return res

print(f"eq((1, 1), (1, 0)) = {eq((1, 1), (1, 0))}")
print(f"eq((1, 0), (1, 0)) = {eq((1, 0), (1, 0))}")
```

```text
eq((1, 1), (1, 0)) = 0
eq((1, 0), (1, 0)) = 1
```

Viewing each matrix as a function $M_i : \{0,1\}^s \times \{0,1\}^{s'} \to \mathbb{F}$ and $z$ as $z : \{0,1\}^{s'} \to \mathbb{F}$, their multilinear extensions are

$$
\widetilde{M_i}(X, Y) := \sum_{x \in \{0, 1 \}^{s}} \sum_{y \in \{0, 1 \}^{s'}} M_i(x, y) \cdot \widetilde{eq}(x, X) \cdot \widetilde{eq}(y, Y), \qquad \widetilde{z}(Y) := \sum_{y \in \{0, 1 \}^{s'}} z(y) \cdot \widetilde{eq}(y, Y).
$$

Then the multilinear polynomial

$$
H_i((X_1, X_2)) := \sum_{y_1, y_2, y_3 \in \{0, 1 \}} \widetilde{M_i}((X_1, X_2), (y_1, y_2, y_3)) \cdot \widetilde{z}(y_1, y_2, y_3)
$$

is the multilinear extension of the matrix-vector product $M_i \cdot z \in \mathbb{F}^4$.

```python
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

# Precompute the multilinear extensions once so later cells stay fast and readable
M_mles = [mle_matrix(M) for M in (M1, M2, M3)]
z1_mle = mle_vec(z1)
```

The CCS relation $1 \cdot (M_1 \cdot z \circ M_2 \cdot z) + (-1) \cdot (M_3 \cdot z) = \vec{0}$ now becomes the zero-check $G((x_1, x_2)) = 0$ for all $(x_1, x_2) \in \{0,1\}^2$, where

$$
\begin{aligned}
G((X_1, X_2)) := & 1 \cdot \left(\sum_{y \in \{0, 1 \}^3} \widetilde{M_1}((X_1, X_2), y) \cdot \widetilde{z}(y)\right) \cdot \left(\sum_{y \in \{0, 1 \}^{3}} \widetilde{M_2}((X_1, X_2), y) \cdot \widetilde{z}(y)\right) \\
&+ (-1) \cdot \left(\sum_{y \in \{0, 1 \}^{3}} \widetilde{M_3}((X_1, X_2), y) \cdot \widetilde{z}(y)\right).
\end{aligned}
$$

```python
# Prover constructs the constraint polynomial G(X1, X2)
H = [eval_H(M, z1_mle) for M in M_mles]
G = H[0] * H[1] - H[2]
print(f"G(X1, X2) = {G}")
```

```text
G(X1, X2) = 21*X1^2*X2^2 - 17*X1^2*X2 - 15*X1*X2^2 + 2*X1^2 + 11*X1*X2 - 2*X1
```

Notice that $G$ is **not** multilinear: multiplying two multilinear polynomials gives **individual degree $2$** in each of $X_1, X_2$ (and total degree $4$). Even though $G$ vanishes at all four Boolean points $(0,0), (1,0), (0,1), (1,1)$, $G$ is **not** the zero polynomial on $\mathbb{F}^2$.

By contrast, the multilinear extension of $G$'s Boolean evaluations,

$$
h((X_1, X_2)) := \sum_{x_1, x_2 \in \{0,1\}} G((x_1, x_2)) \cdot \widetilde{eq}((x_1, x_2), (X_1, X_2)),
$$

*is* identically zero whenever all four constraints hold:

```python
# Sanity check: the MLE h of G|_{0,1}^2 is identically zero
h = sum(G(X1=a1, X2=a2) * eq((a1, a2), (X1, X2)) for a1, a2 in bits(2))
assert h == 0
print(f"h(X1, X2) = {h}")
```

```text
h(X1, X2) = 0
```

> Note that applying this $\widetilde{eq}$-extension is harmless even when a polynomial $G$ is already multilinear: by Lemma 6 of HyperNova, any multilinear $G \in \mathbb{F}[X_1, \dots, X_s]$ satisfies $G(X) = \sum_{x \in \{0,1\}^s} G(x) \cdot \widetilde{eq}(x, X)$.

To check $h \equiv 0$, the verifier samples a random challenge $\beta := (\beta_1, \beta_2) \in \mathbb{F}^2$ and asks the prover to prove $h((\beta_1, \beta_2)) = 0$:

$$
h((\beta_1, \beta_2)) = \sum_{x_1, x_2 \in \{0,1\}} G((x_1, x_2)) \cdot \widetilde{eq}((\beta_1, \beta_2), (x_1, x_2)) = 0.
$$

```python
# Verifier samples beta = (beta1, beta2) (pinned here so the walkthrough is reproducible)
beta = (k(57), k(23))

# The four Lagrange weights eq(x, (57, 23)) for (0,0), (1,0), (0,1), (1,1)
weights = [eq(x, beta) for x in bits(2)]
print("Lagrange weights:", weights)
```

```text
Lagrange weights: [20, 59, 25, 99]
```

Look at those four weights `[20, 59, 25, 99]` (in Row 0, 1, 2, 3 order): checking $h((57, 23)) = 0$ is literally checking the random linear combination

$$
20 \cdot G((0,0)) + 59 \cdot G((1,0)) + 25 \cdot G((0,1)) + 99 \cdot G((1,1)) = 0 \pmod{101}.
$$

Now define the outer sum-check polynomial $Q(X_1, X_2) := G((X_1, X_2)) \cdot \widetilde{eq}((\beta_1, \beta_2), (X_1, X_2))$. Notice the subtle point that often trips people up: **$h \equiv 0$ as a polynomial, yet $Q \not\equiv 0$!** Only the *sum* of $Q$ over $\{0,1\}^2$ equals $h(\beta) = 0$; off the Boolean hypercube, $Q(X_1, X_2)$ has 12 nonzero terms and **individual degree at most $3$** in each variable ($2$ from $G$ plus $1$ from $\widetilde{eq}$). That is why running sum-check on $Q$ ends at a non-trivial evaluation $Q(r) = G(r)\,\widetilde{eq}(\beta, r) \neq 0$.

```python
# Prover forms Q(X1, X2) = G(X1, X2) * eq(beta, (X1, X2))
Q = G * eq(beta, (X1, X2))
assert sum(Q(X1=a1, X2=a2) for a1, a2 in bits(2)) == 0
print(f"Q(X1, X2) = {Q}")
```

```text
Q(X1, X2) = 28*X1^3*X2^3 + 22*X1^3*X2^2 - 16*X1^2*X2^3 + 13*X1^3*X2 + 34*X1^2*X2^2 + 26*X1*X2^3 - 23*X1^3 + 29*X1^2*X2 - 43*X1*X2^2 - 38*X1^2 + 8*X1*X2 - 40*X1
```

### Outer sum-check

The prover and verifier now run sum-check on $\sum_{x_1, x_2 \in \{0,1\}} Q(x_1, x_2) = 0$ with challenges $r = (r_1, r_2)$ and individual degree bound $3$.

#### Round 1

The prover $P$ sends a univariate polynomial $s_1(X_1)$ claimed to equal $Q_1(X_1) := \sum_{x_2 \in \{0,1\}} Q(X_1, x_2)$, keeping $X_1$ free and summing $x_2$ over $\{0,1\}$. The verifier checks two conditions: the **sum check** $s_1(0) + s_1(1) = 0$ and the **degree bound** $\deg(s_1) \le 3$. Without the degree check, a cheating prover could send a high-degree polynomial matching on $\{0, 1\}$ and defeat Schwartz-Zippel soundness.

```python
# Round 1: Prover sends s1(X1); Verifier checks sum == 0 and deg <= 3, then samples r1 = 84
s1 = sum(Q(X2=a2) for a2 in [0, 1])
r1 = k(84)
assert s1(X1=0) + s1(X1=1) == 0 and s1.degree(X1) <= 3
print(f"s1(X1) = {s1}")
print(f"Round 1 check passed; Verifier samples r1 = {r1}.")
```

```text
s1(X1) = 17*X1^3 - 29*X1^2 + 12*X1
Round 1 check passed; Verifier samples r1 = 84.
```

> **Try breaking it (catching a cheating prover):** What happens if the prover lies about the output $t = x \cdot y$ and claims $t = 7$ instead of $6$? Row 2 ($(x_1, x_2) = (0, 1)$) evaluates to $6 - 7 = -1 \equiv 100 \pmod{101}$, so the random linear combination weighted by `[20, 59, 25, 99]` evaluates to $25 \cdot (-1) = -25 \equiv 76 \pmod{101} \neq 0$, and Round 1 immediately rejects an honest sum polynomial $s_1^{\text{bad}}$. (Try editing `z_bad` in interactive mode!)

```python
# Cheating prover corrupts t from 6 to 7 (does not touch honest z1, G, Q, s1)
z_bad = vector(k, [0, 1, 1, 2, 3, 6, 7, 1])
H_bad = [eval_H(M, mle_vec(z_bad)) for M in M_mles]
G_bad = H_bad[0] * H_bad[1] - H_bad[2]
Q_bad = G_bad * eq(beta, (X1, X2))
s1_bad = sum(Q_bad(X2=a2) for a2 in [0, 1])

row2_err = k(G_bad(X1=0, X2=1))
bad_sum = k(s1_bad(X1=0) + s1_bad(X1=1))
print(f"G_bad(0, 1) = {row2_err} (= -1 mod 101)")
print(f"Round 1 sum = {bad_sum} (= -25 mod 101); Verifier accepts? {bad_sum == 0}")
```

```text
G_bad(0, 1) = 100 (= -1 mod 101)
Round 1 sum = 76 (= -25 mod 101); Verifier accepts? False
```

Returning to the honest prover: the verifier computes $s_1(r_1)$ directly, but does not know $Q_1$, so checking $s_1(r_1) = Q_1(r_1)$ continues recursively in Round 2.

#### Round 2

The new claim is $s_1(r_1) = \sum_{x_2 \in \{0,1\}} Q(r_1, x_2)$, so $P$ sends a univariate polynomial $s_2(X_2)$ claimed to equal $Q_2(X_2) := Q(r_1, X_2)$. The verifier checks both $s_2(0) + s_2(1) = s_1(r_1)$ and $\deg(s_2) \le 3$, then samples the second challenge $r_2 \in \mathbb{F}$.

```python
# Round 2: Prover sends s2(X2); Verifier checks sum == s1(84) and deg <= 3, then samples r2 = 31
s2 = Q(X1=r1)
r2 = k(31)
assert s2(X2=0) + s2(X2=1) == s1(X1=r1) and s2.degree(X2) <= 3
print(f"s2(X2) = {s2}")
print(f"Round 2 check passed; Verifier samples r2 = {r2}.")
```

```text
s2(X2) = -18*X2^3 + 37*X2^2 + 27*X2 - 20
Round 2 check passed; Verifier samples r2 = 31.
```

No further outer rounds are needed: to finish, the verifier only needs to check $s_2(r_2) = Q((r_1, r_2))$, where

$$
\begin{aligned}
Q((r_1, r_2)) &= \widetilde{eq}((\beta_1, \beta_2), (r_1, r_2)) \cdot G((r_1, r_2)) \\
&= \widetilde{eq}((\beta_1, \beta_2), (r_1, r_2)) \cdot \left(\left(\sum_{y \in \{0, 1 \}^3} \widetilde{M_1}((r_1, r_2), y) \cdot \widetilde{z}(y)\right) \cdot \left(\sum_{y \in \{0, 1 \}^{3}} \widetilde{M_2}((r_1, r_2), y) \cdot \widetilde{z}(y)\right) \right. \\
&\qquad\qquad\qquad\qquad\quad \left. - \sum_{y \in \{0, 1 \}^{3}} \widetilde{M_3}((r_1, r_2), y) \cdot \widetilde{z}(y)\right).
\end{aligned}
$$

Rather than computing those three inner sums over $\{0,1\}^3$ directly (which takes $O(n)$ work and requires knowing the witness $\omega$), the verifier delegates them to the prover via a batched inner sum-check.

### Batching inner sum-checks

The prover computes and sends the three claimed scalar evaluations for $i \in \{1, 2, 3\}$:

$$
T_i = \sum_{y \in \{0, 1 \}^3} \widetilde{M_i}((r_1, r_2), y) \cdot \widetilde{z}(y).
$$

```python
# Prover computes and sends claimed inner sums (T1, T2, T3) at r = (84, 31)
r = (r1, r2)
T_claims = [k(Hj(X1=r[0], X2=r[1])) for Hj in H]
print(f"(T1, T2, T3) = {tuple(T_claims)}")
```

```text
(T1, T2, T3) = (33, 91, 10)
```

Instead of running three separate sum-checks, the verifier samples a random batching challenge $\alpha \in \mathbb{F}$ and combines them into one sum-check over $\{0,1\}^3$ with challenges $r' = (r'_1, r'_2, r'_3)$:

$$
T := T_1 + \alpha \cdot T_2 + \alpha^2 \cdot T_3 = \sum_{y \in \{0, 1 \}^3} \Bigl(\widetilde{M_1}(r, y) + \alpha \cdot \widetilde{M_2}(r, y) + \alpha^2 \cdot \widetilde{M_3}(r, y)\Bigr) \cdot \widetilde{z}(y).
$$

Because each $\widetilde{M_i}(r, Y)$ and $\widetilde{z}(Y)$ is multilinear in $Y$, their product has **individual degree at most $2$** in each of $Y_1, Y_2, Y_3$.

```python
# Verifier samples alpha = 78 and computes target T; Prover builds the batched inner polynomial
alpha = k(78)
T = sum(alpha^j * Tj for j, Tj in enumerate(T_claims))

M_batched = sum(alpha^j * M(X1=r[0], X2=r[1]) for j, M in enumerate(M_mles))
inner_poly = M_batched * z1_mle

print(f"alpha = {alpha},  target T = {T}")
```

```text
alpha = 78,  target T = 99
```

#### Round 1

The prover $P$ sends a univariate polynomial $q_1(Y_1)$ claimed to equal

$$
f_1(Y_1) := \sum_{y_2, y_3 \in \{0,1\}} \Bigl(\widetilde{M_1}(r, (Y_1, y_2, y_3)) + \alpha \cdot \widetilde{M_2}(r, (Y_1, y_2, y_3)) + \alpha^2 \cdot \widetilde{M_3}(r, (Y_1, y_2, y_3))\Bigr) \cdot \widetilde{z}((Y_1, y_2, y_3)).
$$

```python
# Inner Round 1: Prover sends q1(Y1); Verifier checks sum == T and deg <= 2, samples r'1 = 23
q1 = sum(inner_poly(Y2=b2, Y3=b3) for b2, b3 in bits(2))
r11 = k(23)
assert k(q1(Y1=0) + q1(Y1=1)) == T and q1.degree(Y1) <= 2
print(f"q1(Y1) = {q1}")
print(f"Inner Round 1 passed; Verifier samples r'1 = {r11}.")
```

```text
q1(Y1) = -2*Y1^2 + 16*Y1 - 8
Inner Round 1 passed; Verifier samples r'1 = 23.
```

#### Round 2

The prover sends $q_2(Y_2)$ claimed to equal

$$
f_2(Y_2) := \sum_{y_3 \in \{0,1\}} \Bigl(\widetilde{M_1}(r, (r'_1, Y_2, y_3)) + \alpha \cdot \widetilde{M_2}(r, (r'_1, Y_2, y_3)) + \alpha^2 \cdot \widetilde{M_3}(r, (r'_1, Y_2, y_3))\Bigr) \cdot \widetilde{z}((r'_1, Y_2, y_3)).
$$

```python
# Inner Round 2: Prover sends q2(Y2); Verifier checks sum == q1(23) and deg <= 2, samples r'2 = 96
q2 = sum(inner_poly(Y1=r11, Y3=b3) for b3 in [0, 1])
r22 = k(96)
assert q2(Y2=0) + q2(Y2=1) == q1(Y1=r11) and q2.degree(Y2) <= 2
print(f"q2(Y2) = {q2}")
print(f"Inner Round 2 passed; Verifier samples r'2 = {r22}.")
```

```text
q2(Y2) = 27*Y2^2 + 9*Y2 + 37
Inner Round 2 passed; Verifier samples r'2 = 96.
```

#### Round 3

Finally, $P$ sends $q_3(Y_3)$ claimed to equal

$$
f_3(Y_3) := \Bigl(\widetilde{M_1}(r, (r'_1, r'_2, Y_3)) + \alpha \cdot \widetilde{M_2}(r, (r'_1, r'_2, Y_3)) + \alpha^2 \cdot \widetilde{M_3}(r, (r'_1, r'_2, Y_3))\Bigr) \cdot \widetilde{z}((r'_1, r'_2, Y_3)).
$$

```python
# Inner Round 3: Prover sends q3(Y3); Verifier checks sum == q2(96) and deg <= 2, samples r'3 = 84
q3 = inner_poly(Y1=r11, Y2=r22)
r33 = k(84)
assert q3(Y3=0) + q3(Y3=1) == q2(Y2=r22) and q3.degree(Y3) <= 2
print(f"q3(Y3) = {q3}")
print(f"Inner Round 3 passed; Verifier samples r'3 = {r33}.")
```

```text
q3(Y3) = -45*Y3^2 - 33*Y3 + 19
Inner Round 3 passed; Verifier samples r'3 = 84.
```

Now the verifier evaluates $f_3(r'_3)$ at $r' = (r'_1, r'_2, r'_3)$ and checks $q_3(r'_3) = f_3(r'_3)$:

$$
f_3(r'_3) = \Bigl(\widetilde{M_1}(r, r') + \alpha \cdot \widetilde{M_2}(r, r') + \alpha^2 \cdot \widetilde{M_3}(r, r')\Bigr) \cdot \widetilde{z}(r').
$$

```python
# Verifier evaluates f3(r'3) and checks against q3(r'3)
M_eval = k(M_batched(Y1=r11, Y2=r22, Y3=r33))
z_eval = k(z1_mle(Y1=r11, Y2=r22, Y3=r33))
q3_eval = k(q3(Y3=r33))

assert M_eval * z_eval == q3_eval
print(f"f3(84) = {M_eval * z_eval} == q3(84) = {q3_eval}  (inner sum-check verified!)")
```

```text
f3(84) = 99 == q3(84) = 99  (inner sum-check verified!)
```

Passing this check convinces the verifier (with high probability) that each individual $T_i$ equals $\sum_{y \in \{0, 1\}^3} \widetilde{M_i}(r, y) \cdot \widetilde{z}(y)$.

### Final check

Returning to the end of the outer sum-check, the verifier plugs the now-verified $T_1, T_2, T_3$ into $Q((r_1, r_2))$ and checks it against the prover's outer Round 2 message $s_2(r_2)$:

$$
s_2(r_2) \stackrel{?}{=} \widetilde{eq}((\beta_1, \beta_2), (r_1, r_2)) \cdot (T_1 \cdot T_2 - T_3).
$$

```python
# Verifier closes the outer sum-check using the verified (T1, T2, T3)
outer_rhs = (T_claims[0] * T_claims[1] - T_claims[2]) * eq(beta, r)
assert k(s2(X2=r2)) == outer_rhs
print(f"s2(31) = {k(s2(X2=r2))} == eq(beta, r) * (T1*T2 - T3) = {outer_rhs}  (SuperSpartan verified!)")
```

```text
s2(31) = 86 == eq(beta, r) * (T1*T2 - T3) = 86  (SuperSpartan verified!)
```

Because $s_2(r_2)$ matches the true evaluation $Q((r_1, r_2))$, the entire chain of implications holds with high probability:

$$
\begin{aligned}
s_2(r_2) = \widetilde{eq}((\beta_1, \beta_2), (r_1, r_2)) \cdot (T_1 \cdot T_2 - T_3)
&\overset{\text{w.h.p.}}{\Longrightarrow} \sum_{x_1, x_2 \in \{0,1\}} Q(x_1, x_2) = 0 \\
&\overset{\text{w.h.p.}}{\Longrightarrow} \forall x_1, x_2 \in \{0,1\},\; G((x_1, x_2)) = 0 \\
&\Longrightarrow 1 \cdot (M_1 \cdot z \circ M_2 \cdot z) + (-1) \cdot (M_3 \cdot z) = \vec{0}.
\end{aligned}
$$

### Transcript and oracle summary

Here is everything the prover actually sent over the wire for our $4 \times 8$ CCS instance (scaling as $O(d \log m + \log n + t)$ in general):

| Stage | Prover message | Size (field elements) | Verifier check |
| --- | --- | --- | --- |
| Outer Round 1 | $s_1(X_1)$, $\deg \le 3$ | 4 | $s_1(0) + s_1(1) = 0$, $\deg \le 3$ |
| Outer Round 2 | $s_2(X_2)$, $\deg \le 3$ | 4 | $s_2(0) + s_2(1) = s_1(r_1)$, $\deg \le 3$ |
| Inner claims | $T_1, T_2, T_3$ | 3 | $s_2(r_2) = \widetilde{eq}(\beta, r)(T_1 T_2 - T_3)$ |
| Inner Rounds 1-3 | $q_1, q_2, q_3$, $\deg \le 2$ | $3 \times 3 = 9$ | Round sums, $\deg \le 2$, and $q_3(r'_3) = f_3(r'_3)$ |
| **Total** | | **20 elements** | **Plus oracle evaluations at $(r, r')$** |

> **How does the verifier obtain the final oracle evaluations at $(r, r')$?**
> 1. **Matrix evaluations $\widetilde{M_i}(r, r')$:** if the matrices are *structured*, the verifier computes them directly in logarithmic time; if they are *unstructured* sparse matrices, the prover proves the evaluations in linear time via memory checking (the Spark compiler in the [Spartan paper](https://eprint.iacr.org/2019/550.pdf)).
> 2. **Witness evaluation $\widetilde{z}(r')$:** when the private witness $\omega$ is non-empty, the verifier never reads $z$ in the clear; instead, the prover commits to $\omega$ with a multilinear polynomial commitment scheme and opens $\widetilde{\omega}$ at the final point. We work through that step explicitly by hand in [part 2: HyperNova by Hand](/blog/hypernova-by-hand#commitments-by-hand).

### Conclusion and bridge to HyperNova

We made it! To recap:

1. Any zero-check over a Boolean hypercube reduces to a sum-check via $\widetilde{eq}$ (equivalently, taking a random Lagrange-weighted linear combination of the constraint evaluations).
2. A CCS relation reduces to an **outer sum-check** $\sum_{x \in \{0,1\}^2} Q(x) = 0$ whose final check leaves three linear claims $(r,\; \{T_1, T_2, T_3\})$ of the form $T_j = \sum_{y \in \{0,1\}^3} \widetilde{M}_j(r, y) \cdot \widetilde{z}(y)$, which SuperSpartan settles immediately with a **batched inner sum-check**.

That exact tuple $(r,\; \{T_1, T_2, T_3\})$ is the bridge to **HyperNova**: instead of running the inner sum-check after every step, HyperNova packages $(r,\; \{T_1, T_2, T_3\})$ into a **Linearised CCS (LCCS)** instance and folds it with the next CCS instance, paying for the inner sum-check and commitment opening only once at the very end. That is what we build by hand in [part 2: HyperNova by Hand](/blog/hypernova-by-hand).

Thanks for reading!
