# Personal Research Site

Editorial academic research homepage for Alberto Centelles, built with [Astro](https://astro.build) (static output + KaTeX math) and configured for [Cloudflare Workers Static Assets](https://developers.cloudflare.com/workers/static-assets/).

## Structure

- `src/data/profile.ts`: bio, affiliations, research areas, and contact/profile links (GitHub, email, Google Scholar, X, ORCID).
- `src/content/publications/*.md`: publication entries (Markdown body renders as the expandable abstract with KaTeX math; frontmatter holds authors, venue, ePrint/code links, highlights, and BibTeX).
- `src/content/talks/*.md`: future talks and slides (currently holds only a `draft: true` template; navigation and `/talks` activate automatically when a non-draft entry is added).
- `src/content/writing/*.md`: future technical posts (currently holds only a `draft: true` template; navigation and `/writing` activate automatically when a non-draft entry is added).
- `wrangler.jsonc`: Cloudflare Workers static assets deployment configuration.

## Commands

```sh
npm run dev       # Local Astro dev server (http://localhost:4321)
npm run build     # Typecheck (astro check) and build static output into dist/
npm run preview   # Preview built dist/ locally
```

## Deploying to Cloudflare Workers

Update `site` in `astro.config.mjs` (and `name` or custom routes in `wrangler.jsonc`) once your domain is chosen. Note that Wrangler 4 requires Node `>= 22.15` (for example `nvm use 26`, not Node `23.7.0`):

```sh
nvm use 26
npx wrangler login
npm run cf:deploy
```
