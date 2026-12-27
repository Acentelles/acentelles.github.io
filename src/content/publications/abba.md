---
title: "ABBA: Lattice-based Commitments from Commutators"
shortTitle: "ABBA"
authors:
  - "Alberto Centelles"
  - "Andrew Mendelsohn"
year: 2026
date: "2026-04-14"
venue: "PQCrypto 2026 (LNCS 16491, pp. 252-286, Springer) · Cryptology ePrint Archive 2026/148"
venueShort: "PQCrypto 2026"
venueUrl: "https://pqcrypto2026.irisa.fr/"
doiUrl: "https://doi.org/10.1007/978-3-032-22695-2_9"
eprint: "2026/148"
eprintUrl: "https://eprint.iacr.org/2026/148"
codeUrl: "https://github.com/Acentelles/ABBA-LEAN"
codeChipText: "Lean 4 Proofs"
slidesUrl: "/slides/abba-slides.pdf"
tags:
  - "Lattice Cryptography"
summary: "A linearly homomorphic lattice-based commitment scheme built from sums of quaternion commutators modulo q, serving as a compact drop-in replacement for Ajtai commitments."
highlights:
  - "Proves statistical uniformity and reductions from worst-case lattice problems (SIVP) to commutator-SIS on structured quaternionic lattices."
  - "Replaces Ajtai commitments in Neo, obtaining a 25% commitment size reduction with comparable efficiency."
bibtex: |
  @inproceedings{centelles2026abba,
    author    = {Alberto Centelles and Andrew Mendelsohn},
    title     = {{ABBA}: Lattice-based Commitments from Commutators},
    booktitle = {Post-Quantum Cryptography (PQCrypto 2026)},
    series    = {Lecture Notes in Computer Science},
    volume    = {16491},
    pages     = {252--286},
    publisher = {Springer},
    year      = {2026},
    doi       = {10.1007/978-3-032-22695-2_9},
    note      = {Cryptology ePrint Archive, Paper 2026/148}
  }
---

We study the cryptographic properties of sums of commutators of quaternions modulo $q$. We show that for certain parameters, the distribution of the sum of commutators of uniformly random elements with elements sampled from a discrete Gaussian is statistically close to uniform. We also give reductions from worst-case lattice problems such as $\text{SIVP}$ to $\text{SIS}$-style problems defined using commutators on structured quaternionic lattices. Together these results indicate one-wayness and collision resistance of the sum-of-commutators function, under worst-case assumptions on lattices.

We use this to develop a linearly homomorphic commitment scheme, dubbed ABBA, which in many cases can be substituted for the widely-used Ajtai commitment scheme. We demonstrate the utility of the properties of commutation by replacing the Ajtai commitments used in Neo (a state-of-the-art folding scheme from lattices) with ABBA commitments, obtaining a $25\%$ commitment size reduction and an almost equally efficient scheme.
