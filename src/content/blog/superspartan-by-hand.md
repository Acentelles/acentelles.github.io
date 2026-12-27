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

This article was originally written as a SageMath Jupyter notebook, available [here](https://github.com/Acentelles/blogposts/tree/main/superspartan). You can also run every code cell directly in this page via **Enable Interactive Mode** above, or download the updated `.ipynb` file.

## Introduction

The [sum-check protocol](https://dl.acm.org/doi/pdf/10.1145/146585.146605) is like one of those magic tricks that, even after you have seen how it works, still makes your mind do acrobatics every time you watch it applied.

Any polynomial identity over a Boolean hypercube can be transformed into an instance of sum-check, making the protocol surprisingly general.

Since sum-check lies at the core of [HyperNova](https://eprint.iacr.org/2023/573.pdf)'s folding techniques, we first work through its details on a simpler case: checking a single [Customisable Constraint System (CCS)](https://eprint.iacr.org/2023/552.pdf) instance using SuperSpartan's polynomial IOP.

## Transforming any check into a sum-check

The goal of the sum-check protocol is to verify that an untrusted prover computed the following sum correctly, where $f \in \mathbb{F}[X_1, \dots, X_l]$ is a multivariate polynomial (not necessarily multilinear) with individual degree at most $d_j$ in each variable $X_j$:

$$
\begin{aligned}
T &= \sum_{x \in \{0,1\}^l} f(x) \\
&= \sum_{x_1 \in \{0,1\}} \sum_{x_2 \in \{0,1\}} \cdots \sum_{x_l \in \{0,1\}} f(x_1, x_2, \dots, x_l)
\end{aligned}
$$

After $l$ rounds (each checking both the sum relation and a degree bound), the protocol reduces the claim to a single evaluation check $f(r_1, \dots, r_l) = c$ at a random point $(r_1, \dots, r_l) \in \mathbb{F}^l$. By the [Schwartz-Zippel lemma](https://en.wikipedia.org/wiki/Schwartz%E2%80%93Zippel_lemma), if the verifier's checks pass, the original sum holds except with probability at most $\sum_{j=1}^l d_j / |\mathbb{F}|$.

Suppose we have a polynomial $f$ and a target polynomial $v$ encoding expected evaluations $v(x_i) = v_i$ on a subdomain $H$, and a prover wants to convince a verifier that $\forall x_i \in H,\; f(x_i) = v(x_i)$. Whenever every $v_i = 0$, this is called a **zero-check**. Any equality check $f(x_i) = v(x_i)$ reduces to a zero-check on $f(x) - v(x) = 0$.

For example, in vanilla [Plonk](https://eprint.iacr.org/2019/953.pdf), $f$ is a univariate polynomial encoding an execution trace and $H$ is a multiplicative subgroup of roots of unity (e.g. $H := \{\zeta^1, \zeta^2, \dots, \zeta^8\}$).

In [HyperPlonk](https://eprint.iacr.org/2022/1355.pdf) (a variant of Plonk that turns zero-checks into sum-checks), $H$ is the Boolean hypercube $\{0,1\}^l$ (all $2^l$ binary tuples of length $l$), and $f$ is a multivariate polynomial such that $\forall x \in \{0,1\}^l,\; f(x) = 0$. For instance, for $l = 3$,

$$
H := \{0,1\}^3 = \{(0,0,0), (0,0,1), (0,1,0), (0,1,1), (1,0,0), (1,0,1), (1,1,0), (1,1,1)\}.
$$

*To apply the sum-check protocol, we need a statement of the form $\sum_{x\in \{0,1\}^l} f(x) = 0$.*

Clearly, if $\forall x \in \{0,1\}^l,\; f(x) = 0$, then $\sum_{x\in \{0,1\}^l} f(x) = 0$, but the converse does not hold: for instance, $f((0,0,1)) = -1$, $f((0,1,0)) = 1$, and $f(x) = 0$ elsewhere sums to $0$ without vanishing identically on $\{0,1\}^l$.

To overcome this, we define the multilinear equality polynomial:

$$
\begin{aligned}
\widetilde{eq} : &\mathbb{F}^l \times \mathbb{F}^l \to \mathbb{F} \\
&(X_1, X_2) \mapsto 1, \quad \text{if } X_1 = X_2 \text{ for } X_1, X_2 \in \{0,1\}^l \\
&(X_1, X_2) \mapsto 0, \quad \text{if } X_1 \neq X_2 \text{ for } X_1, X_2 \in \{0,1\}^l
\end{aligned}
$$

Explicitly,

$$
\widetilde{eq}(X_1, X_2) := \prod_{j=1}^l \bigl((1-X_{1,j})(1-X_{2,j}) + X_{1,j} X_{2,j}\bigr).
$$

> We place a tilde over a function $g$ to emphasize that $\widetilde{g}$ is a **multilinear** polynomial (degree at most $1$ in each variable).
>
> Throughout the worked SageMath code below, we use $\mathbb{F}_{101}$ as a small toy field so polynomials stay easy to inspect by hand; real deployments use $|\mathbb{F}| \ge 2^{128}$ so the Schwartz-Zippel soundness error is negligible. In the 10-variable polynomial ring `R`, lowercase names `(x1, x2, y1, y2, y3)` stand for the hypercube indices $(x_1, x_2, y_1, y_2, y_3)$, while doubled names `(x11, x22, y11, y22, y33)` stand for the free field variables $(X_1, X_2, Y_1, Y_2, Y_3)$.

```python
k = GF(101)

# (x1, x2, y1, y2, y3) = hypercube indices; (x11, x22, y11, y22, y33) = free variables (X1, X2, Y1, Y2, Y3)
R = PolynomialRing(k, 10, "x1, x2, y1, y2, y3, x11, x22, y11, y22, y33")
x1, x2, y1, y2, y3, x11, x22, y11, y22, y33 = R.gens()
```

```python
eqx = ((1 - x1)*(1 - x11) + x1*x11) * ((1 - x2)*(1 - x22) + x2*x22)
eqy = ((1 - y1)*(1 - y11) + y1*y11) * ((1 - y2)*(1 - y22) + y2*y22) * ((1 - y3)*(1 - y33) + y3*y33)

eqx(x1=1, x2=1, x11=1, x22=0)
```

```text
0
```

*Together with the sum-check protocol, $\widetilde{eq}$ reduces the zero-check $\forall x \in \{0,1\}^l,\; f(x) = 0$ to a single sum-check.* Define

$$
\begin{aligned}
h : \mathbb{F}^l &\to \mathbb{F} \\
X &\mapsto \sum_{x \in \{0,1\}^l} f(x) \cdot \widetilde{eq}(x, X).
\end{aligned}
$$

> Note that $X$ is a free variable while $x$ is summed over $\{0,1\}^l$. The polynomial $h$ is the unique **multilinear extension (MLE)** of the restriction of $f$ to $\{0,1\}^l$: for every $X \in \{0,1\}^l$, $h(X) = f(X)$.

For example, if $X = (1,0,1)$, then $h((1,0,1)) = \sum_{x \in \{0,1\}^l} f(x) \cdot \widetilde{eq}(x, (1,0,1)) = f((1,0,1))$.

*The main difference between $f$ and $h$ is that $f$ can have high individual degree $d$, whereas $h$ is multilinear (individual degree at most $1$ in each variable).*

> Just as a univariate polynomial of degree at most $d$ has $d + 1$ coefficients and is uniquely determined by $d + 1$ evaluations, a multilinear polynomial in $l$ variables has $2^l$ monomials (each variable with exponent $0$ or $1$) and is uniquely determined by its $2^l$ evaluations on $\{0,1\}^l$.

Therefore, if $\forall Y \in \{0,1\}^l,\; h(Y) = f(Y) = 0$, then $h$ vanishes at all $2^l$ Boolean inputs and must be the **zero polynomial**, $h \equiv 0$.

**The verifier has reduced the zero-check to testing whether $h$ is the zero polynomial.**

By the Schwartz-Zippel lemma, we can test $h \equiv 0$ by evaluating $h$ at a random challenge $r \in \mathbb{F}^l$: checking $h(r) = \sum_{x \in \{0,1\}^l} f(x) \cdot \widetilde{eq}(x, r) = 0$ is now an exact sum-check instance. In short,

$$
h(r) = 0 \overset{\text{w.h.p.}}{\Longrightarrow} h \equiv 0 \Longrightarrow \forall Y \in \{0,1\}^l,\; h(Y) = 0 \Longrightarrow \forall x\in \{0,1\}^l,\; f(x) = 0.
$$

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

where:
- $z := (\omega, x, 1) \in \mathbb{F}^n$,
- $x \in \mathbb{F}^l$ are the public inputs,
- $\omega \in \mathbb{F}^{n - l - 1}$ are the private witness entries,
- $M_j \cdot z$ denotes matrix-vector multiplication,
- $\bigcirc$ (binary $\circ$) denotes the Hadamard (entrywise) product of vectors, and
- $\vec{0} \in \mathbb{F}^m$ is the all-zero vector of length $m$.

Expanded, a CCS equation reads

$$
c_1 \cdot \overbrace{(M_{j_1} \cdot z \circ \cdots \circ M_{j_{|S_1|}} \cdot z)}^{j_a \in S_1} + \cdots + c_q \cdot \overbrace{(M_{j_1} \cdot z \circ \cdots \circ M_{j_{|S_q|}} \cdot z)}^{j_a \in S_q} = \vec{0}.
$$

In our Fibonacci example, $m = 4$, $n = 8$, $t = 3$ matrices ($M_1, M_2, M_3$), $q = 2$ terms with multisets $S_1 = \{1, 2\}$ and $S_2 = \{3\}$, and constants $c_1 = 1$, $c_2 = -1$.

### A Fibonacci CCS relation

The three equations $x_2 + x_1 = x$, $y_1 \cdot y_2 = y$, and $x \cdot y = t$ translate directly into

$$
c_1 \cdot (M_1 \cdot z \circ M_2 \cdot z) + c_2 \cdot (M_3 \cdot z) = \vec{0}
$$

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
= \overbrace{\begin{bmatrix} 0 \\ 0 \\ 0 \\ 0 \end{bmatrix}}^{\vec{0}}
\end{aligned}
$$

> Because sum-check runs over Boolean hypercubes, we pad the dimensions to powers of two: $m = 4 = 2^2$ constraints (rows) and $n = 8 = 2^3$ total entries in $z = (\omega, x, 1)$ (columns). We padded $M_1, M_2, M_3$ with a dummy fourth row $[0, \dots, 0]$ so the CCS relation holds trivially on row $3$.

```python
M1 = Matrix(k, [
    [1,1,0,0,0,0,0,0],
    [0,0,0,0,1,0,0,0],
    [0,0,1,0,0,0,0,0],
    [0,0,0,0,0,0,0,0]
])

M2 = Matrix(k, [
    [0,0,0,0,0,0,0,1],
    [0,0,0,1,0,0,0,0],
    [0,0,0,0,0,1,0,0],
    [0,0,0,0,0,0,0,0]
])

M3 = Matrix(k, [
    [0,0,1,0,0,0,0,0],
    [0,0,0,0,0,1,0,0],
    [0,0,0,0,0,0,1,0],
    [0,0,0,0,0,0,0,0]
])

# First iteration: z = (w, x, 1)
w = []
x = [0,1,1,2,3,6,6]
z1 = vector(k, w + x + [1])

# CCS relation check
1 * (M1*z1.column()).elementwise_product(M2*z1.column()) - (M3*z1.column()) == vector(k, [0,0,0,0]).column()
```

```text
True
```

```python
m = M1.nrows()
n = M1.ncols()

(m, n)
```

```text
(4, 8)
```

### Transforming the CCS relation into a sum-check

We now turn the matrix-vector constraint into a sum over Boolean hypercubes. Let $s = \log m = 2$ and $s' = \log n = 3$. Viewing each matrix as a function $M_i : \{0,1\}^s \times \{0,1\}^{s'} \to \mathbb{F}$ and $z$ as $z : \{0,1\}^{s'} \to \mathbb{F}$, their multilinear extensions are

$$
\widetilde{M_i}(X, Y) := \sum_{x \in \{0, 1 \}^{s}} \sum_{y \in \{0, 1 \}^{s'}} M_i(x, y) \cdot \widetilde{eq}(x, X) \cdot \widetilde{eq}(y, Y)
$$

$$
\widetilde{z}(Y) := \sum_{y \in \{0, 1 \}^{s'}} z(y) \cdot \widetilde{eq}(y, Y).
$$

Then the multilinear polynomial

$$
\begin{aligned}
f_i : \mathbb{F}^{s} &\to \mathbb{F} \\
(X_1, X_2) &\mapsto \sum_{y_1 \in \{0, 1 \}}\sum_{y_2 \in \{0, 1 \}}\sum_{y_3 \in \{0, 1 \}} \widetilde{M_i}((X_1, X_2), (y_1, y_2, y_3)) \cdot \widetilde{z}(y_1, y_2, y_3)
\end{aligned}
$$

is the multilinear extension of the vector $M_i \cdot z \in \mathbb{F}^4$.

```python
# From-binary-to-decimal index maps
row = x1 + 2*x2
col = y1 + 2*y2 + 4*y3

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

# Precompute the multilinear extensions once so later cells stay fast and readable
M1_mle, M2_mle, M3_mle = Mi_linear(M1), Mi_linear(M2), Mi_linear(M3)
z1_mle = z_linear(z1)

def Mi_z_prod(Mi_mle, z_mle):
    return sum([
        Mi_mle(y11=b1, y22=b2, y33=b3) * z_mle(y11=b1, y22=b2, y33=b3)
        for b1 in [0,1] for b2 in [0,1] for b3 in [0,1]
    ])
```

The CCS relation $1 \cdot (M_1 \cdot z \circ M_2 \cdot z) + (-1) \cdot (M_3 \cdot z) = \vec{0}$ becomes the zero-check $G((x_1, x_2)) = 0$ for all $(x_1, x_2) \in \{0,1\}^2$, where

$$
\begin{aligned}
G((X_1, X_2)) := & 1 \cdot \left(\sum_{y \in \{0, 1 \}^3} \widetilde{M_1}((X_1, X_2), y) \cdot \widetilde{z}(y)\right) \cdot \left(\sum_{y \in \{0, 1 \}^{3}} \widetilde{M_2}((X_1, X_2), y) \cdot \widetilde{z}(y)\right) \\
&+ (-1) \cdot \left(\sum_{y \in \{0, 1 \}^{3}} \widetilde{M_3}((X_1, X_2), y) \cdot \widetilde{z}(y)\right).
\end{aligned}
$$

```python
G = Mi_z_prod(M1_mle, z1_mle) * Mi_z_prod(M2_mle, z1_mle) - Mi_z_prod(M3_mle, z1_mle)
G
```

```text
21*x11^2*x22^2 - 17*x11^2*x22 - 15*x11*x22^2 + 2*x11^2 + 11*x11*x22 - 2*x11
```

Notice that $G$ has **individual degree $2$** in each of $X_1, X_2$ (and total degree $4$), because it multiplies two multilinear polynomials. To run a zero-check on $\forall (x_1, x_2) \in \{0,1\}^2,\; G((x_1, x_2)) = 0$, we take the multilinear extension of $G$'s Boolean evaluations:

$$
\begin{aligned}
h : \mathbb{F} \times \mathbb{F} &\to \mathbb{F} \\
(X_1, X_2) &\mapsto \sum_{x_1 \in \{0,1\}}\sum_{x_2 \in \{0,1\}} G((x_1, x_2)) \cdot \widetilde{eq}((x_1, x_2), (X_1, X_2)) \\
&=  G((0, 0)) \cdot \widetilde{eq}((0, 0), (X_1, X_2)) + G((0, 1)) \cdot \widetilde{eq}((0, 1), (X_1, X_2)) \\
&+ G((1, 0)) \cdot \widetilde{eq}((1, 0), (X_1, X_2)) + G((1, 1)) \cdot \widetilde{eq}((1, 1), (X_1, X_2)).
\end{aligned}
$$

Because $h$ is multilinear in $2$ variables, it has $4$ monomials ($1, X_1, X_2, X_1 X_2$) and is uniquely determined by its $4$ evaluations on $\{0,1\}^2$. Since $h((x_1, x_2)) = G((x_1, x_2)) = 0$ on all four points, $h$ must be the zero polynomial.

```python
h = sum([
    G(x11=a1, x22=a2) * eqx(x1=a1, x2=a2, x11=x11, x22=x22)
    for a1 in [0,1] for a2 in [0,1]
])
h
```

```text
0
```

> Note that there is no harm in applying this $\widetilde{eq}$-extension if $G$ is already multilinear: for any multilinear $G \in \mathbb{F}[X_1, \dots, X_s]$, $G(X) = \sum_{x \in \{0,1\}^s} G(x) \cdot \widetilde{eq}(x, X)$ (Lemma 6 of HyperNova).

By the Schwartz-Zippel lemma, the verifier samples a random challenge $\beta := (\beta_1, \beta_2) \in \mathbb{F}^2$ and tests $h((\beta_1, \beta_2)) = 0$:

$$
h((\beta_1, \beta_2)) = \sum_{x_1 \in \{0,1\}}\sum_{x_2 \in \{0,1\}} G((x_1, x_2)) \cdot \widetilde{eq}((\beta_1, \beta_2), (x_1, x_2)) = 0.
$$

```python
# In a real protocol these are sampled with k.random_element(); we pin them so the walkthrough stays reproducible
beta1, beta2 = k(57), k(23)
(beta1, beta2)
```

```text
(57, 23)
```

> Note that $\widetilde{eq}((\beta_1, \beta_2), (x_1, x_2)) = ((1-\beta_1)(1-x_1) + \beta_1 x_1) \cdot ((1-\beta_2)(1-x_2) + \beta_2 x_2)$ is generally nonzero when $\beta_1, \beta_2 \notin \{0,1\}$.

Define the outer sum-check polynomial $Q(X_1, X_2) := G((X_1, X_2)) \cdot \widetilde{eq}((\beta_1, \beta_2), (X_1, X_2))$. Since $G$ has individual degree $2$ and $\widetilde{eq}$ has individual degree $1$, $Q$ has **individual degree at most $3$** in each variable.

```python
Q = G * eqx(x1=beta1, x2=beta2)
Q
```

```text
28*x11^3*x22^3 + 22*x11^3*x22^2 - 16*x11^2*x22^3 + 13*x11^3*x22 + 34*x11^2*x22^2 + 26*x11*x22^3 - 23*x11^3 + 29*x11^2*x22 - 43*x11*x22^2 - 38*x11^2 + 8*x11*x22 - 40*x11
```

> **Protocol roadmap:** we run two sum-checks with two distinct challenge vectors:
> - **Outer sum-check** (challenges $r = (r_1, r_2)$, individual degree $\le 3$): proves $\sum_{x \in \{0,1\}^2} Q(x) = 0$, reducing to evaluating $G(r)$.
> - **Batched inner sum-check** (challenges $r' = (r'_1, r'_2, r'_3)$, individual degree $\le 2$): proves $T_j = \sum_{y\in \{0,1\}^{3}} \widetilde{M}_j(r,y) \cdot \widetilde{z}(y)$ for $j \in \{1, 2, 3\}$ so the verifier can finish evaluating $G(r)$.

### Outer sum-check

The prover and verifier run sum-check on

$$
\sum_{x_1 \in \{0,1\}}\sum_{x_2 \in \{0,1\}} Q(x_1, x_2) = 0.
$$

```python
sum([Q(x11=a1, x22=a2) for a1 in [0,1] for a2 in [0,1]]) == 0
```

```text
True
```

#### Round 1

The prover $P$ sends the verifier $V$ a univariate polynomial $s_1(X_1)$ claimed to equal $Q_1(X_1) := \sum_{x_2 \in \{0,1\}} Q(X_1, x_2)$, keeping the first variable free and summing the second over $\{0,1\}$.

```python
Q1 = sum([Q(x22=a2) for a2 in [0,1]])
s1 = Q1
s1
```

```text
17*x11^3 - 29*x11^2 + 12*x11
```

The verifier checks two conditions: the **sum check** $s_1(0) + s_1(1) = 0$ and the **degree bound** $\deg(s_1) \le 3$. Without the degree check, a cheating prover could send a higher-degree polynomial matching on $\{0, 1\}$ and defeat Schwartz-Zippel soundness.

```python
s1(x11=0) + s1(x11=1) == 0 and s1.degree(x11) <= 3
```

```text
True
```

Next, the verifier samples a random challenge $r_1 \in \mathbb{F}$ to test $s_1(r_1) = Q_1(r_1)$.

```python
r1 = k(84)
r1
```

```text
84
```

The verifier computes $s_1(r_1)$ directly, but does not know $Q_1$, so checking $s_1(r_1) = Q_1(r_1)$ continues recursively in Round 2.

#### Round 2

The new claim is $s_1(r_1) = \sum_{x_2 \in \{0,1\}} Q(r_1, x_2)$, so $P$ sends a univariate polynomial $s_2(X_2)$ claimed to equal $Q_2(X_2) := Q(r_1, X_2)$.

```python
Q2 = Q(x11=r1)
s2 = Q2
s2
```

```text
-18*x22^3 + 37*x22^2 + 27*x22 - 20
```

The verifier checks both $s_2(0) + s_2(1) = s_1(r_1)$ and $\deg(s_2) \le 3$.

```python
s2(x22=0) + s2(x22=1) == s1(x11=r1) and s2.degree(x22) <= 3
```

```text
True
```

The verifier then samples a random challenge $r_2 \in \mathbb{F}$ to test $s_2(r_2) = Q_2(r_2)$.

```python
r2 = k(31)
r2
```

```text
31
```

No further recursion is needed for the outer sum-check: to finish, the verifier only needs to check $s_2(r_2) = Q((r_1, r_2))$, where

$$
\begin{aligned}
Q((r_1, r_2)) &= \widetilde{eq}((\beta_1, \beta_2), (r_1, r_2)) \cdot G((r_1, r_2)) \\
&= \widetilde{eq}((\beta_1, \beta_2), (r_1, r_2)) \cdot \left(\left(\sum_{y \in \{0, 1 \}^3} \widetilde{M_1}((r_1, r_2), y) \cdot \widetilde{z}(y)\right) \cdot \left(\sum_{y \in \{0, 1 \}^{3}} \widetilde{M_2}((r_1, r_2), y) \cdot \widetilde{z}(y)\right) \right. \\
&\qquad\qquad\qquad\qquad\quad \left. - \sum_{y \in \{0, 1 \}^{3}} \widetilde{M_3}((r_1, r_2), y) \cdot \widetilde{z}(y)\right).
\end{aligned}
$$

Rather than computing those three inner sums over $\{0,1\}^3$ directly (which would take $O(n)$ work for large $n$), the verifier delegates them to the prover via a batched inner sum-check.

### Batching inner sum-checks

The prover computes and sends the three claimed inner sums for $i \in \{1, 2, 3\}$:

$$
\begin{aligned}
T_i &= \sum_{y \in \{0, 1 \}^3} \widetilde{M_i}((r_1, r_2), y) \cdot \widetilde{z}(y) \\
&= \sum_{y_1 \in \{0, 1 \}} \sum_{y_2 \in \{0, 1 \}} \sum_{y_3 \in \{0, 1 \}} \widetilde{M_i}((r_1, r_2), (y_1, y_2, y_3)) \cdot \widetilde{z}((y_1, y_2, y_3)).
\end{aligned}
$$

```python
def Ti_generator(Mi_mle, z_mle):
    return sum([
        Mi_mle(x11=r1, x22=r2, y11=b1, y22=b2, y33=b3) * z_mle(y11=b1, y22=b2, y33=b3)
        for b1 in [0,1] for b2 in [0,1] for b3 in [0,1]
    ])

T1 = Ti_generator(M1_mle, z1_mle)
T2 = Ti_generator(M2_mle, z1_mle)
T3 = Ti_generator(M3_mle, z1_mle)
(T1, T2, T3)
```

```text
(33, -10, 10)
```

Instead of running three separate sum-checks, the verifier samples a random batching challenge $\alpha \in \mathbb{F}$ and combines them into a single sum-check:

$$
\begin{aligned}
T := T_1 + \alpha \cdot T_2 + \alpha^2 \cdot T_3 &= \sum_{y \in \{0, 1 \}^3} \Bigl(\widetilde{M_1}((r_1, r_2), y) + \alpha \cdot \widetilde{M_2}((r_1, r_2), y) \\
&\qquad\qquad + \alpha^2 \cdot \widetilde{M_3}((r_1, r_2), y)\Bigr) \cdot \widetilde{z}(y).
\end{aligned}
$$

Because each $\widetilde{M_i}((r_1, r_2), Y)$ and $\widetilde{z}(Y)$ is multilinear in $Y$, their product has **individual degree at most $2$** in each of $Y_1, Y_2, Y_3$.

```python
alpha = k(78)
T = T1 + alpha * T2 + alpha^2 * T3

# Precompute the batched polynomial in (y11, y22, y33)
M_batched = M1_mle(x11=r1, x22=r2) + alpha * M2_mle(x11=r1, x22=r2) + alpha^2 * M3_mle(x11=r1, x22=r2)
inner_poly = M_batched * z1_mle

(alpha, T)
```

```text
(78, -2)
```

#### Round 1

The prover $P$ sends a univariate polynomial $q_1(Y_1)$ claimed to equal

$$
\begin{aligned}
f_1(Y_1) := \sum_{y_2 \in \{0,1\}}\sum_{y_3 \in \{0,1\}} \Bigl(&\widetilde{M_1}((r_1, r_2), (Y_1, y_2, y_3)) + \alpha \cdot \widetilde{M_2}((r_1, r_2), (Y_1, y_2, y_3)) \\
&+ \alpha^2 \cdot \widetilde{M_3}((r_1, r_2), (Y_1, y_2, y_3))\Bigr) \cdot \widetilde{z}((Y_1, y_2, y_3)).
\end{aligned}
$$

```python
f1 = sum([inner_poly(y22=b2, y33=b3) for b2 in [0,1] for b3 in [0,1]])
q1 = f1
q1
```

```text
-2*y11^2 + 16*y11 - 8
```

The verifier checks $q_1(0) + q_1(1) = T$ and $\deg(q_1) \le 2$, then samples a random challenge $r'_1 \in \mathbb{F}$.

```python
r11 = k(23)
(q1(y11=0) + q1(y11=1) == T and q1.degree(y11) <= 2, r11)
```

```text
(True, 23)
```

#### Round 2

The new claim is $q_1(r'_1) = \sum_{y_2, y_3 \in \{0,1\}} (\widetilde{M_1} + \alpha \widetilde{M_2} + \alpha^2 \widetilde{M_3})((r_1, r_2), (r'_1, y_2, y_3)) \cdot \widetilde{z}((r'_1, y_2, y_3))$, so $P$ sends a univariate polynomial $q_2(Y_2)$ claimed to equal

$$
\begin{aligned}
f_2(Y_2) := \sum_{y_3 \in \{0,1\}} \Bigl(&\widetilde{M_1}((r_1, r_2), (r'_1, Y_2, y_3)) + \alpha \cdot \widetilde{M_2}((r_1, r_2), (r'_1, Y_2, y_3)) \\
&+ \alpha^2 \cdot \widetilde{M_3}((r_1, r_2), (r'_1, Y_2, y_3))\Bigr) \cdot \widetilde{z}((r'_1, Y_2, y_3)).
\end{aligned}
$$

```python
f2 = sum([inner_poly(y11=r11, y33=b3) for b3 in [0,1]])
q2 = f2
q2
```

```text
27*y22^2 + 9*y22 + 37
```

The verifier checks $q_2(0) + q_2(1) = q_1(r'_1)$ and $\deg(q_2) \le 2$, then samples $r'_2 \in \mathbb{F}$.

```python
r22 = k(96)
(q2(y22=0) + q2(y22=1) == q1(y11=r11) and q2.degree(y22) <= 2, r22)
```

```text
(True, 96)
```

#### Round 3

Finally, $P$ sends a univariate polynomial $q_3(Y_3)$ claimed to equal

$$
\begin{aligned}
f_3(Y_3) := \Bigl(&\widetilde{M_1}((r_1, r_2), (r'_1, r'_2, Y_3)) + \alpha \cdot \widetilde{M_2}((r_1, r_2), (r'_1, r'_2, Y_3)) \\
&+ \alpha^2 \cdot \widetilde{M_3}((r_1, r_2), (r'_1, r'_2, Y_3))\Bigr) \cdot \widetilde{z}((r'_1, r'_2, Y_3)).
\end{aligned}
$$

```python
f3 = inner_poly(y11=r11, y22=r22)
q3 = f3
q3
```

```text
-45*y33^2 - 33*y33 + 19
```

The verifier checks $q_3(0) + q_3(1) = q_2(r'_2)$ and $\deg(q_3) \le 2$, then samples the final challenge $r'_3 \in \mathbb{F}$.

```python
r33 = k(84)
(q3(y33=0) + q3(y33=1) == q2(y22=r22) and q3.degree(y33) <= 2, r33)
```

```text
(True, 84)
```

Now the verifier evaluates $f_3(r'_3)$ directly and checks $q_3(r'_3) = f_3(r'_3)$:

$$
\begin{aligned}
f_3(r'_3) = \Bigl(&\widetilde{M_1}((r_1, r_2), (r'_1, r'_2, r'_3)) + \alpha \cdot \widetilde{M_2}((r_1, r_2), (r'_1, r'_2, r'_3)) \\
&+ \alpha^2 \cdot \widetilde{M_3}((r_1, r_2), (r'_1, r'_2, r'_3))\Bigr) \cdot \widetilde{z}((r'_1, r'_2, r'_3)).
\end{aligned}
$$

```python
c1 = (
    M1_mle(x11=r1, x22=r2, y11=r11, y22=r22, y33=r33)
    + alpha * M2_mle(x11=r1, x22=r2, y11=r11, y22=r22, y33=r33)
    + alpha^2 * M3_mle(x11=r1, x22=r2, y11=r11, y22=r22, y33=r33)
) * z1_mle(y11=r11, y22=r22, y33=r33)

(c1, c1 == q3(y33=r33))
```

```text
(-2, True)
```

Passing this check convinces the verifier (with high probability) that

$$
T_1 + \alpha \cdot T_2 + \alpha^2 \cdot T_3 = \sum_{y \in \{0, 1 \}^3} \bigl(\widetilde{M_1}((r_1, r_2), y) + \alpha \cdot \widetilde{M_2}((r_1, r_2), y) + \alpha^2 \cdot \widetilde{M_3}((r_1, r_2), y)\bigr) \cdot \widetilde{z}(y),
$$

and therefore that each individual $T_1, T_2, T_3$ matches $\sum_{y \in \{0, 1\}^3} \widetilde{M_i}((r_1, r_2), y) \cdot \widetilde{z}(y)$.

### Final check

Returning to the end of the outer sum-check, the verifier still needed to verify that the prover's final message $s_2(r_2)$ equals $Q((r_1, r_2))$. With the verified values $T_1, T_2, T_3$ in hand, the verifier computes $Q((r_1, r_2))$ directly and checks it against $s_2(r_2)$:

$$
s_2(r_2) \stackrel{?}{=} \widetilde{eq}((\beta_1, \beta_2), (r_1, r_2)) \cdot (T_1 \cdot T_2 - T_3).
$$

```python
s2(x22=r2) == (T1 * T2 - T3) * eqx(x11=r1, x22=r2, x1=beta1, x2=beta2)
```

```text
True
```

Because $s_2(r_2)$ matches the true evaluation $Q((r_1, r_2))$, the entire chain of implications holds with high probability:

$$
\begin{aligned}
s_2(r_2) = \widetilde{eq}((\beta_1, \beta_2), (r_1, r_2)) \cdot (T_1 \cdot T_2 - T_3)
&\overset{\text{w.h.p.}}{\Longrightarrow} \sum_{x_1 \in \{0,1\}}\sum_{x_2 \in \{0,1\}} Q(x_1, x_2) = 0 \\
&\overset{\text{w.h.p.}}{\Longrightarrow} \forall x_1, x_2 \in \{0,1\},\; G((x_1, x_2)) = 0 \\
&\Longrightarrow 1 \cdot (M_1 \cdot z \circ M_2 \cdot z) + (-1) \cdot (M_3 \cdot z) = \vec{0}.
\end{aligned}
$$

> **How does the verifier actually obtain the final oracle evaluations?**
> 1. **Matrix evaluations $\widetilde{M_i}(r, r')$:** if the matrices are *structured*, the verifier can evaluate them directly in logarithmic time; if they are *unstructured* sparse matrices, the prover proves the evaluations in linear time using memory-checking techniques (the Spark compiler from the [Spartan paper](https://eprint.iacr.org/2019/550.pdf)).
> 2. **Witness evaluation $\widetilde{z}(r')$:** when the private witness $\omega$ is non-empty, the verifier does not read $z$ in the clear; instead, the prover commits to $\omega$ using a multilinear polynomial commitment scheme and opens $\widetilde{\omega}$ at the final point. We work through that step explicitly by hand in [part 2: HyperNova by Hand](/blog/hypernova-by-hand#commitments-by-hand).

### Conclusion

We made it! To recap, we have shown how:

**1.** Any zero-check over a Boolean hypercube reduces to a sum-check via the multilinear equality polynomial $\widetilde{eq}$ and the Schwartz-Zippel lemma.

**2.** A CCS relation turns into an outer sum-check $\sum_{x_1, x_2 \in \{0,1\}} Q(x_1, x_2) = 0$ whose final evaluation $Q(r)$ depends on three inner sums $\sum_{y\in \{0,1\}^{3}} \widetilde{M}_j(r,y) \cdot \widetilde{z}(y)$ for $j \in \{1, 2, 3\}$, which are proved together in one batched inner sum-check.

**The main idea of HyperNova is to fold and delay those inner sum-checks across many iterations**, opening the folded commitment only once at the end. This is explored in [part 2: HyperNova by Hand](/blog/hypernova-by-hand).

Thanks for reading!
