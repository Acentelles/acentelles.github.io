---
title: "Pretzel: Compact Lattice Signatures from Module-LWE and Module-SIS"
shortTitle: "Pretzel"
authors:
  - "Alberto Centelles Hidalgo"
  - "Justin Thaler"
  - "Markos Georghiades"
year: 2026
date: "2026-10-09"
venue: "Cryptology ePrint Archive, Paper 2026/2970"
eprint: "2026/2970"
eprintUrl: "https://eprint.iacr.org/2026/2970"
codeUrl: "https://github.com/a16z/pq-cryptography"
codeLabel: "a16z/pq-cryptography"
tags:
  - "Lattice Cryptography"
  - "Post-Quantum Signatures"
summary: "An ML-DSA-style lattice signature scheme using iterative rejection sampling whose signatures are 52 to 59% smaller than ML-DSA across NIST categories 2, 3, and 5, with a QROM proof from Module-LWE and Module-SIS alone."
highlights:
  - "52 to 59% smaller signatures than ML-DSA across NIST categories 2, 3, and 5, while signing and verifying faster in all three categories."
  - "1,361-byte signatures at category 3 (14% smaller than SHUTTLE's 1,589 bytes)."
  - "QROM security proof eliminates self-target assumptions by adapting Poremba's LWE-phase technique to Module-LWE."
bibtex: |
  @misc{cryptoeprint:2026/2970,
    author       = {Alberto Centelles Hidalgo and Justin Thaler and Markos Georghiades},
    title        = {Pretzel: Compact Lattice Signatures from {Module-LWE} and {Module-SIS}},
    howpublished = {Cryptology {ePrint} Archive, Paper 2026/2970},
    year         = {2026},
    url          = {https://eprint.iacr.org/2026/2970}
  }
---

We present Pretzel, a lattice-based signature scheme in the style of ML-DSA. Across parameter sets targeting NIST security categories 2, 3, and 5, its signatures are $52$ to $59\%$ smaller than ML-DSA's, it signs and verifies faster in all three categories, and its quantum security proof needs fewer assumptions. Across all three parameter sets, Pretzel produces smaller signatures than SHUTTLE (Ming et al., ASIACRYPT 2026), the recent state of the art for iterative rejection sampling from Module-LWE. At category 3, for example, Pretzel's $1{,}361$-byte signatures are $14\%$ smaller than SHUTTLE's $1{,}589$ bytes. Unlike the quantum analyses of ML-DSA and SHUTTLE, Pretzel's security proof in the quantum random oracle model needs no self-target assumption: it relies only on Module-LWE and Module-SIS.

Like SHUTTLE, Pretzel builds on Gärtner's iterative rejection sampling (CRYPTO 2025). Its sampler keeps the response exactly on its target distribution after every update, which allows a substantially narrower mask than SHUTTLE's. Its verifier also enforces an additional bound on the response coefficients. This bound lets the security proof adapt Poremba's LWE-phase technique (ITCS 2023) to Module-LWE and rely on Module-LWE and Module-SIS alone.
