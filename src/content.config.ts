import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const publications = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/publications' }),
  schema: z.object({
    title: z.string(),
    shortTitle: z.string().optional(),
    authors: z.array(z.string()),
    year: z.number().int(),
    date: z.string(), // YYYY-MM or YYYY-MM-DD for chronological sorting
    venue: z.string(),
    venueShort: z.string().optional(), // e.g. "PQCrypto 2026"
    venueUrl: z.string().url().optional(),
    doiUrl: z.string().url().optional(),
    eprint: z.string().optional(), // e.g. "2026/3543"
    eprintUrl: z.string().url().optional(),
    arxiv: z.string().optional(),
    pdfUrl: z.string().url().optional(),
    slidesUrl: z.string().optional(),
    slidesChipText: z.string().optional(),
    codeUrl: z.string().url().optional(),
    codeLabel: z.string().optional(),
    codeChipText: z.string().optional(),
    tags: z.array(z.string()).default([]),
    summary: z.string(),
    highlights: z.array(z.string()).default([]),
    bibtex: z.string(),
    featured: z.boolean().default(true),
    draft: z.boolean().default(false),
  }),
});

const talks = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/talks' }),
  schema: z.object({
    title: z.string(),
    venue: z.string(),
    location: z.string().optional(),
    date: z.string(),
    slidesUrl: z.string().optional(),
    videoUrl: z.string().url().optional(),
    summary: z.string().optional(),
    draft: z.boolean().default(false),
  }),
});

const blog = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/blog' }),
  schema: z.object({
    title: z.string(),
    date: z.string(),
    summary: z.string(),
    tags: z.array(z.string()).default([]),
    series: z.string().optional(),
    seriesPart: z.number().int().optional(),
    originalUrl: z.string().url().optional(),
    originalVenue: z.string().optional(),
    notebookUrl: z.string().url().optional(),
    ipynbUrl: z.string().optional(),
    interactive: z.boolean().default(false),
    externalUrl: z.string().url().optional(),
    draft: z.boolean().default(false),
  }),
});

export const collections = { publications, talks, blog };
