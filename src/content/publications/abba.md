---
title: "ABBA: Lattice-based Commitments from Commutators"
shortTitle: "ABBA"
authors:
  - "Alberto Centelles"
  - "Andrew Mendelsohn"
year: 2026
date: "2026-01-20"
venue: "Cryptology ePrint Archive, Paper 2026/148"
eprint: "2026/148"
eprintUrl: "https://eprint.iacr.org/2026/148"
codeUrl: "https://github.com/Acentelles/ABBA-LEAN"
codeLabel: "ABBA-LEAN"
tags:
  - "Lattice Cryptography"
summary: "A linearly homomorphic lattice-based commitment scheme built from sums of quaternion commutators modulo q, serving as a compact drop-in replacement for Ajtai commitments."
highlights:
  - "Proves statistical uniformity and reductions from worst-case lattice problems (SIVP) to commutator-SIS on structured quaternionic lattices."
  - "Replaces Ajtai commitments in Neo, obtaining a 25% commitment size reduction with comparable efficiency."
bibtex: |
  @misc{cryptoeprint:2026/148,
    author       = {Alberto Centelles and Andrew Mendelsohn},
    title        = {{ABBA}: Lattice-based Commitments from Commutators},
    howpublished = {Cryptology {ePrint} Archive, Paper 2026/148},
    year         = {2026},
    url          = {https://eprint.iacr.org/2026/148}
  }
---

We study the cryptographic properties of sums of commutators of quaternions modulo $q$. We show that for certain parameters, the distribution of the sum of commutators of uniformly random elements with elements sampled from a discrete Gaussian is statistically close to uniform. We also give reductions from worst-case lattice problems such as $\text{SIVP}$ to $\text{SIS}$-style problems defined using commutators on structured quaternionic lattices. Together these results indicate one-wayness and collision resistance of the sum-of-commutators function, under worst-case assumptions on lattices.

We use this to develop a linearly homomorphic commitment scheme, dubbed ABBA, which in many cases can be substituted for the widely-used Ajtai commitment scheme. We demonstrate the utility of the properties of commutation by replacing the Ajtai commitments used in Neo (a state-of-the-art folding scheme from lattices) with ABBA commitments, obtaining a $25\%$ commitment size reduction and an almost equally efficient scheme.
