---
title: "Aerie: Efficient Aggregation of Falcon Signatures"
shortTitle: "Aerie"
authors:
  - "Alberto Centelles"
  - "Quang Dao"
  - "Mohammadtaghi Badakhshan"
  - "Justin Thaler"
year: 2026
date: "2026-09-01"
venue: "Cryptology ePrint Archive, Paper 2026/2501"
eprint: "2026/2501"
eprintUrl: "https://eprint.iacr.org/2026/2501"
codeUrl: "https://github.com/a16z/aerie"
codeLabel: "a16z/aerie"
tags:
  - "Signature Aggregation"
  - "Lattice Cryptography"
summary: "A lattice-based SNARK over the Akita polynomial commitment scheme that aggregates Falcon-512 and Falcon-1024 signatures without recursion, proving algebraic, norm, and byte-format checks."
highlights:
  - "Aggregates 32,768 Falcon-512 signatures in 0.65 s (~50,800 sigs/s) on an Apple M4 Max without GPU acceleration."
  - "42.1 bytes per signature including per-signature salts, or about 66 KiB total if signatures share one salt."
  - "Verifies in 54 ms on one core (10x faster than checking signatures individually)."
bibtex: |
  @misc{cryptoeprint:2026/2501,
    author       = {Alberto Centelles and Quang Dao and Mohammadtaghi Badakhshan and Justin Thaler},
    title        = {Aerie: Efficient Aggregation of {Falcon} Signatures},
    howpublished = {Cryptology {ePrint} Archive, Paper 2026/2501},
    year         = {2026},
    url          = {https://eprint.iacr.org/2026/2501}
  }
---

The post-quantum signatures selected by NIST are ten to over a hundred times larger than the elliptic-curve signatures they replace. Moreover, unlike the BLS signatures that blockchains use to aggregate validator votes, they do not aggregate natively. Both problems can be addressed with a SNARK: a short proof that a batch of signatures is valid, replacing the signatures themselves.

The prevailing approach, central to Ethereum's roadmap, pairs hash-based signatures with hash-based SNARKs. This is slow because the prover must prove many hash evaluations per signature. We instead aggregate lattice-based signatures with a lattice-based SNARK.

We present Aerie, a proof system for aggregating Falcon-512 and Falcon-1024 signatures. By retaining each signature's short random salt in the aggregate, Aerie lets the verifier compute the hashes directly. The proof then covers only algebraic and norm checks. Aerie combines protocols tailored to these checks with the Akita polynomial commitment scheme. Unlike prior Falcon aggregation schemes, it also proves that the signatures satisfy Falcon's byte-format requirements.

On an Apple M4 Max laptop without GPU acceleration, Aerie aggregates $32{,}768$ Falcon-512 signatures, roughly the number of validator votes in one Ethereum slot, in $0.65$ seconds. A single proof covers the whole batch, with no recursion. The aggregate is $42.1$ bytes per signature including the salts, or about $66\text{ KiB}$ in total if the signatures share one salt. It verifies in $54$ milliseconds on one core, $10\times$ faster than checking the signatures individually. On one core, proving takes only about $8\times$ as long as individual verification. We prove knowledge soundness of Aerie in the classical random-oracle model and derive aggregate unforgeability from Falcon's security.
