---
title: "Dovetail: Efficient Aggregation of ML-DSA Signatures"
shortTitle: "Dovetail"
authors:
  - "Alberto Centelles"
  - "Quang Dao"
  - "Justin Thaler"
year: 2026
date: "2026-12-20"
venue: "Cryptology ePrint Archive, Paper 2026/3543"
eprint: "2026/3543"
eprintUrl: "https://eprint.iacr.org/2026/3543"
codeUrl: "https://github.com/a16z/dovetail"
codeLabel: "a16z/dovetail"
tags:
  - "Signature Aggregation"
  - "Lattice Cryptography"
summary: "A lattice-based SNARK for aggregating standardized ML-DSA signatures at all three NIST security levels, proving SHAKE256 hashing over a binary field and modular arithmetic over prime fields under a single bit commitment."
highlights:
  - "Compresses 32,768 ML-DSA-44 signatures (~79 MB) into a ~114 KB proof (~700x smaller than raw signatures)."
  - "Aggregates about 27,000 ML-DSA-44 signatures per second on an Apple M5 Max laptop, with proof size growing by about 1 KB per batch doubling."
  - "Knowledge sound in the classical random-oracle model under Module-SIS."
bibtex: |
  @misc{cryptoeprint:2026/3543,
    author       = {Alberto Centelles and Quang Dao and Justin Thaler},
    title        = {Dovetail: Efficient Aggregation of {ML-DSA} Signatures},
    howpublished = {Cryptology {ePrint} Archive, Paper 2026/3543},
    year         = {2026},
    url          = {https://eprint.iacr.org/2026/3543}
  }
---

Post-quantum signatures are large: under ML-DSA, NIST's primary post-quantum signature standard, a signature takes at least $2{,}420$ bytes, compared with $64$ bytes for the elliptic-curve signatures it replaces. Systems that check many signatures therefore need to compress them into one short proof that every signature in a batch is valid. For ML-DSA, this proof must cover both hashing (SHAKE256), which is cheap to prove over binary fields, and modular arithmetic, which is cheap to prove over prime fields.

We present Dovetail, a lattice-based SNARK for aggregating ML-DSA signatures at all three security levels of the standard. On an Apple M5 Max laptop, our implementation aggregates about $27{,}000$ ML-DSA-44 signatures per second. It compresses a batch of $32{,}768$ signatures into a proof of about $114\text{ KB}$, about $700$ times smaller than the signatures themselves and $14$ times smaller than the aggregate from recent work on ML-DSA aggregation by Zhang and Zhang (ePrint 2026). The proof grows by only about $1\text{ KB}$ each time the batch size doubles. For large enough batch sizes, checking the proof takes less work than verifying the signatures directly, and producing it takes only $22$ to $33$ times as much.

Dovetail proves the SHAKE256 hashing in ML-DSA verification over a binary field and the modular arithmetic over prime fields, yet commits to every witness value only once, as bits, with a single lattice commitment scheme. A single joint opening then suffices for both the hashing and the arithmetic, which keeps the proof small. We prove Dovetail knowledge sound in the classical random-oracle model under Module-SIS.
