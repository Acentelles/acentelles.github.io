# Personal Research Site

Editorial academic research homepage for Alberto Centelles, built with [Astro](https://astro.build) (static output + KaTeX math) and published via GitHub Pages at `https://acentelles.github.io`.

## Structure

- `src/data/profile.ts`: bio, affiliations, previous organizations, research areas, and contact/profile links.
- `src/content/publications/*.md`: publication entries (Markdown body renders as the expandable abstract with KaTeX math; frontmatter holds authors, venue, ePrint/code links, highlights, and BibTeX).
- `src/content/talks/*.md`: future talks and slides (holds a `draft: true` template; navigation and `/talks` activate automatically when a non-draft entry is added).
- `src/content/writing/*.md`: future technical posts (holds a `draft: true` template; navigation and `/writing` activate automatically when a non-draft entry is added).
- `.github/workflows/deploy.yml`: GitHub Actions workflow that runs `npm run build` and deploys `dist/` to GitHub Pages on every push to `main`.

## Commands

```sh
npm run dev       # Local Astro dev server (http://localhost:4321)
npm run build     # Typecheck (astro check) and build static output into dist/
npm run preview   # Preview built dist/ locally
```

## Publishing to GitHub Pages (`https://acentelles.github.io`)

1. Create a public GitHub repository named `Acentelles/acentelles.github.io` (or `Acentelles/Acentelles.github.io`).
2. Add it as `origin` and push `main`:
   ```sh
   git remote add origin git@github.com:Acentelles/acentelles.github.io.git
   git push -u origin main
   ```
3. In GitHub **Settings -> Pages**, set **Source** to **GitHub Actions**. Every push to `main` builds and publishes automatically.
