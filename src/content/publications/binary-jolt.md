---
title: "Binary Jolt: Fast Post-Quantum Proofs for RISC-V over Binary Fields"
shortTitle: "Binary Jolt"
authors:
  - "Quang Dao"
  - "Alberto Centelles"
  - "Michael Zhu"
  - "Markos Georghiades"
  - "Andrew Tretyakov"
  - "Alexander Frolov"
  - "Justin Thaler"
year: 2026
date: "2026-12-18"
venue: "Cryptology ePrint Archive, Paper 2026/3477"
eprint: "2026/3477"
eprintUrl: "https://eprint.iacr.org/2026/3477"
codeUrl: "https://github.com/a16z/binary-jolt"
codeLabel: "a16z/binary-jolt"
tags:
  - "Zero-Knowledge & zkVMs"
  - "Post-Quantum Proofs"
summary: "A hash-based post-quantum zkVM over binary fields for 64-bit RISC-V (RV64IM) introducing vectorized memory ports and multi-level BitZ so instructions and precompiles execute in a single cycle at 128 bits of provable security."
highlights:
  - "Proves 4.7 to 24.7 million RISC-V instructions per second on an Apple M5 Max (18 threads) with proofs of a few hundred KiB verifying in a few milliseconds."
  - "Vectorized memory ports execute full-block precompiles such as a Keccak permutation in one cycle; multi-level BitZ proves integer multiplication and division with polylogarithmic proof size."
  - "Completeness and round-by-round knowledge soundness of the RV64IM polynomial IOP formally proved in Lean against the official Sail RISC-V specification."
bibtex: |
  @misc{cryptoeprint:2026/3477,
    author       = {Quang Dao and Alberto Centelles and Michael Zhu and Markos Georghiades and Andrew Tretyakov and Alexander Frolov and Justin Thaler},
    title        = {Binary Jolt: Fast Post-Quantum Proofs for {RISC-V} over Binary Fields},
    howpublished = {Cryptology {ePrint} Archive, Paper 2026/3477},
    year         = {2026},
    url          = {https://eprint.iacr.org/2026/3477}
  }
---

Zero-knowledge virtual machines (zkVMs) such as Jolt (EUROCRYPT 2024) prove the execution of RISC-V programs over a large prime field, where integer arithmetic is natural but standard hash functions such as Keccak are expensive to prove. Magnetar (ePrint 2026) instead works over a binary field, where the costs reverse: bitwise operations and standard hashes are cheap to prove, so a post-quantum zkVM can use a standard hash as its only cryptographic primitive, even in recursion. Two costs remain. First, integer arithmetic is expensive over a binary field. Second, when a program calls a built-in operation such as a hash, known as a precompile, the operation must read its inputs from the program's memory and write its outputs back: a Keccak permutation reads and writes $25$ words, whereas an ordinary instruction accesses one.

We present Binary Jolt, a zkVM over $\mathbb{F}_{2^{128}}$ that makes integer arithmetic and precompiles cheap at $128$ bits of provable security. Every RISC-V instruction and every precompile call takes one cycle, a single step of the execution trace. The prover commits only a few hundred bits per cycle. A precompile call adds only the values that the trace and memory lack and a one-hot pointer to its cycle, at a soundness error logarithmic in the length of the execution.

We introduce two new techniques to achieve these properties. Vectorized memory ports let one cycle read or write a whole block of memory, committing only the block's first address, so that a Keccak permutation takes one cycle. Multi-level BitZ builds on BitZ (ePrint 2026) to prove integer multiplication and division with polylogarithmic proof size and verifier time, and with security that does not decrease as the witness grows.

We prove in Lean that Binary Jolt's polynomial IOP for RV64IM, without precompiles, is complete and round-by-round knowledge sound with respect to the official Sail model of RISC-V. Our Rust implementation, on an Apple M5 Max with $18$ threads, proves $4.7$ to $24.7$ million RISC-V instructions per second across our benchmarks that execute at least $4$ million instructions. Its proofs are a few hundred kibibytes and verify in a few milliseconds.
