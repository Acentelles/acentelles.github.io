---
title: "Whiteout: Low-Overhead Statistical Zero Knowledge for Lattice-Based Succinct Arguments"
shortTitle: "Whiteout"
authors:
  - "Quang Dao"
  - "Markos Georghiades"
  - "Amirhossein Khajehpour"
  - "Alberto Centelles"
  - "Omid Bodaghi"
  - "Giuseppe Vitto"
  - "Mohammadtaghi Badakhshan"
  - "Fengrun (Freya) Liu"
  - "Jiapeng Zhang"
  - "Justin Thaler"
year: 2026
date: "2026-12-17"
venue: "Cryptology ePrint Archive, Paper 2026/3534"
eprint: "2026/3534"
eprintUrl: "https://eprint.iacr.org/2026/3534"
codeUrl: "https://github.com/a16z/jolt"
codeLabel: "a16z/jolt"
tags:
  - "Lattice Cryptography"
  - "Zero-Knowledge & zkVMs"
summary: "A compiler making any sumcheck-based argument over the Akita polynomial commitment scheme statistically zero knowledge under Module-SIS, with nearly fixed proof and verification overhead."
highlights:
  - "Adds 7 to 13 KiB to Jolt proofs of 2^20 to 2^24 cycles and 7 to 10 ms to single-threaded verification."
  - "Adds 12.4 KiB (0.9%) and 0.17 s (16 threads) for 32,768 Falcon-512 signatures in Aerie."
  - "Over 40x cheaper for the verifier than the LaZer toolkit while also adding less to proof size and proving time."
bibtex: |
  @misc{cryptoeprint:2026/3534,
    author       = {Quang Dao and Markos Georghiades and Amirhossein Khajehpour and Alberto Centelles and Omid Bodaghi and Giuseppe Vitto and Mohammadtaghi Badakhshan and Fengrun Liu and Jiapeng Zhang and Justin Thaler},
    title        = {Whiteout: Low-Overhead Statistical Zero Knowledge for Lattice-Based Succinct Arguments},
    howpublished = {Cryptology {ePrint} Archive, Paper 2026/3534},
    year         = {2026},
    url          = {https://eprint.iacr.org/2026/3534}
  }
---

Lattice-based polynomial commitments have made post-quantum succinct arguments small and fast to verify: the Jolt zkVM compiled with the Akita polynomial commitment (ePrint 2026) proves RISC-V executions of up to $2^{30}$ cycles with proofs of about $100\text{ KB}$ that verify in tens of milliseconds. But these arguments are not zero knowledge, and existing lattice-based zero-knowledge arguments have large proofs, slow verification, or hide the witness only computationally under Module-LWE.

We present Whiteout, a compiler that makes any sumcheck-based argument over Akita statistically zero knowledge and keeps it sound under Module-SIS. Whiteout ports the BlindFold recipe for elliptic-curve arguments (Vega, S&P 2026) to lattices: hide the prover's messages, defer the verifier's checks on them, randomize the witness of those checks, and prove the randomized statement without zero knowledge. As in the LaZer toolkit (ePrint 2026), the prover randomizes only the short witness left after a few Akita folds, using an LNP22-style $\Sigma$-protocol (CRYPTO 2022). The overhead thus stays nearly fixed as the statement grows. For efficiency, structured projections check the exact norm of the masked witness with no digits or range checks, and Gärtner's iterative rejection sampling (CRYPTO 2025) narrows the mask.

We implement Whiteout and measure its overhead on Jolt and Aerie (ePrint 2026), which aggregates Falcon signatures. For Jolt traces of $2^{20}$ to $2^{24}$ cycles, enough to prove possession of a valid mobile driving licence, it adds $7$ to $13\text{ KiB}$ to the proof and, on one thread, $2.2$ to $25\%$ to proving time and $7$ to $10\text{ ms}$ to verification. For $32{,}768$ Falcon-512 signatures in Aerie, it adds $12.4\text{ KiB}$ ($0.9\%$) to the aggregate and $0.17\text{ s}$ to aggregation with $16$ threads. Against the LaZer toolkit, the closest prior system, Whiteout's zero knowledge is over $40$ times cheaper for the verifier and also adds less to proof size and proving time.
