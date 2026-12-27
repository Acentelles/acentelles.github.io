# Progress Log

## 2026-12-25

- Created the Astro static personal research site (`code/personal-site`, initial commit `3d47655`) configured for Cloudflare Workers Static Assets (`wrangler.jsonc`) with KaTeX math (`remark-math` + `rehype-katex`), sitemap generation, light/dark themes, topic filtering, expandable abstracts, and one-click BibTeX copy.
- Populated the six approved publications (`src/content/publications/`): Dovetail (`ePrint 2026/3543`), Binary Jolt (`a16z/binary-jolt`), Whiteout (`ePrint 2026/3534`), Pretzel (`ePrint 2026/2970`), Aerie (`ePrint 2026/2501`), and ABBA (`ePrint 2026/148`). Excluded Jolt Atlas, unpublished drafts, talks, and blog posts; `talks` and `writing` collections hold draft templates and remain hidden until non-draft entries are added.
- Registered the project in `projects/personal-site/PROJECT.md` and `projects/README.md`.
- Verification receipts:

| Check | Result |
| --- | --- |
| `npm run build` (`astro check && astro build`) | Passed: 10 files checked, 0 errors, 0 warnings; 2 pages built in 640 ms |
| Output audit (`dist/index.html`) | 6 `.pub-item` entries, 50 KaTeX spans, 0 emdashes, no Jolt Atlas / talks / writing routes |
| `wrangler deploy --dry-run` (Node `v26.13.1`) | Passed: 66 static assets bundled (`0.31 KiB` Worker metadata) |

- Open items: add optional Scholar/X/ORCID links and final custom domain in `src/data/profile.ts` and `astro.config.mjs`; deploy via `nvm use 26 && npm run cf:deploy`.
- Updated Binary Jolt (`src/content/publications/binary-jolt.md`, commit `7967958`) with `ePrint 2026/3477` (`https://eprint.iacr.org/2026/3477`) in venue, badge, link, and BibTeX; `npm run build` passed (0 errors, 674 ms, 3 ePrint URL matches in `dist/index.html`).
- Updated profile (`src/data/profile.ts`, `src/pages/index.astro`, `src/styles/global.css`, commit `140ad80`): switched email to `zk_albi@proton.me`, removed a16z from current affiliations/bio (Imperial College London only), and added a `Previously` block (`a16z`, `ICME Labs`, `Heliax (Anoma)`, `Adjoint`); `npm run build` passed (0 errors, 657 ms).
- Updated bio wording (`src/data/profile.ts`, commit `b4549f8`): changed "PhD researcher" to "PhD candidate"; `npm run build` passed (0 errors).
- Tightened bio focus sentence (`src/data/profile.ts`, commit `6425a7a`): "My work focuses on post-quantum signatures, lattice-based proof systems, and verifiable computation."; `npm run build` passed (0 errors).
- Removed "Sum-check & polynomial commitments" from `interests` (`src/data/profile.ts`, commit `0fa1bdf`); `npm run build` passed (0 errors).
- Renamed "Post-quantum signature aggregation" to "Post-quantum signatures" in `interests` (`src/data/profile.ts`, commit `8c947e6`); `npm run build` passed (0 errors).
- Next step: review the rendered page locally (`npm run dev`), adjust bio/links/domain if needed, and deploy to Cloudflare Workers.

## 2026-12-26

- Configured GitHub Pages publishing for `https://acentelles.github.io` (`astro.config.mjs`, `src/layouts/BaseLayout.astro`, `.github/workflows/deploy.yml`, `README.md`, `CLAUDE.md`, commit `47748c7`); `npm run build` passed (0 errors, `dist/sitemap-0.xml` emits `https://acentelles.github.io/`).
- Archived the two existing 2024 Jekyll posts from `Acentelles/acentelles.github.io` (`a422765`) locally to `archive/jekyll-2024-posts/` (`2024-08-05-hypernova-by-hand.md`, 40,166 B; `2024-08-05-superspartan-by-hand.md`, 33,172 B), deleted the temporary remote `archive/jekyll-2024` branch, pushed `main` (`98a94f6`), made `Acentelles/acentelles.github.io` public, enabled GitHub Pages (`build_type: workflow`), and ran deploy workflow `51987061341` (build 23 s, deploy 9 s, status: `success`).
- Live URL: `https://acentelles.github.io/`.
- Next step: optionally purchase and attach `albertocentelles.com` later, and add talks or technical writing when ready.

## 2026-12-27

- Added conference venue and DOI support (`venueShort`, `doiUrl` in `src/content.config.ts`, `src/components/PublicationItem.astro`, `src/styles/global.css`) and updated ABBA (`src/content/publications/abba.md`, commit `8029734`) to **PQCrypto 2026** (Springer, DOI `10.1007/978-3-032-22695-2_9`, `@inproceedings` BibTeX); pushed to `origin/main` (`e997ba2`), Actions run `52033506567` succeeded.
- Fixed PQCrypto 2026 badge link and LNCS volume (`src/content.config.ts`, `src/components/PublicationItem.astro`, `src/content/publications/abba.md`, commit `59d1e97`): verified via Crossref that DOI `10.1007/978-3-032-22695-2_9` is valid but `link.springer.com` is currently returning `503 Backend is unhealthy`; added `venueUrl` pointing the `PQCrypto 2026` badge to `https://pqcrypto2026.irisa.fr/` (HTTP 200), restored `ePrint ↗` as primary chip ahead of `DOI ↗`, and corrected LNCS volume from `16295` to `16491`; `npm run build` passed (0 errors).
- Relabeled ABBA's repository chip from `Code (ABBA-LEAN)` to `Lean 4 Proofs` (`codeChipText` in `src/content.config.ts`, `src/components/PublicationItem.astro`, `src/content/publications/abba.md`, commit `33a29db`) and pushed `main` to `origin` (`5a6cff2`, Actions run `52091671799` succeeded).
- Embedded and fixed the two 2024 Heliax/Anoma articles (`src/content/writing/superspartan-by-hand.md`, `src/content/writing/hypernova-by-hand.md`, commit `1823e99`), upgrading `src/pages/writing/[...slug].astro`, `src/pages/index.astro`, `src/content.config.ts`, and `src/styles/global.css` with homepage Technical Writing section, collapsible TOC, series prev/next links, dark-mode Shiki code styling, attached Jupyter output blocks, and horizontal-scrolling display KaTeX. Fixed math/notation errors across both posts (`\widetilde{M_1}\cdot\widetilde{M_1} \to \widetilde{M_1}\cdot\widetilde{M_2}`, 8-zero RHS vector to 4-zero, `\times` to `$x$`, `m-l-1` to `n-l-1`, `c_1` to `c_2`, `\log m` to `\log n`, missing `\alpha M_2 + \alpha^2 M_3` in HyperNova Round 3, wrong `L_i` in Domino Effect, Python list vs `vector(k, ...)` addition, broken multiline single-`$` aligned blocks, raw HTML, and broken relative link). Verification: `npm run build` passed (0 errors, 5 pages in 851 ms; SuperSpartan 276 KaTeX / 36 display, HyperNova 253 KaTeX / 41 display, 0 `katex-error`, 0 leaked LaTeX).
- Added a worked `Commitments by Hand` section to `src/content/writing/hypernova-by-hand.md` (commit `81378dd`) over the prime-order-$101$ curve $E(\mathbb{F}_{89}): y^2 = x^3 + x + 9$: witness/public split $\widetilde{z}(Y_1, Y_2, Y_3) = (1 - Y_3)\widetilde{\omega}(Y_1, Y_2) + Y_3\widetilde{\mathrm{io}}(Y_1, Y_2)$, additive Pedersen folding $C'_3 = C'_1 + \rho C'_2$, full 2-round IPA opening ($4 \to 2 \to 1$) at $(77, 5)$ with every curve point and scalar checked in exact modular arithmetic, and closing the final sum-check check `M_comb * z3_eval == q3(30)` (also fixed two stale notebook outputs `q2` and `q3` from the 2024 export so every round sums consistently). Verification: `npm run build` passed (0 errors, 971 ms; HyperNova 352 KaTeX / 53 display, 0 `katex-error`, 0 leaked LaTeX).
- Renamed `writing` collection, routes (`/blog`, `/blog/superspartan-by-hand`, `/blog/hypernova-by-hand`), nav label, and homepage heading to `Blog` (commit `ac392b1`); `npm run build` passed (0 errors, 928 ms, zero `/writing` references remaining).
- Next step: apply the reviewed SuperSpartan fixes if requested, then push `main` to `origin` when the user confirms.
