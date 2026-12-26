import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const files = (name: string) => glob({ pattern: '**/*.md', base: `./src/content/${name}` });

const posts = defineCollection({
  loader: files('posts'),
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    excerpt: z.string().optional(),
    tags: z.array(z.string()).default([]),
  }),
});

// "date" on projects and gallery only sets the order. It isn't shown.
const projects = defineCollection({
  loader: files('projects'),
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    description: z.string().optional(),
    tags: z.array(z.string()).default([]),
    url: z.url().optional(),
  }),
});

const gallery = defineCollection({
  loader: files('gallery'),
  schema: ({ image }) => z.object({
    title: z.string(),
    date: z.coerce.date(),
    image: image().optional(),
    description: z.string().optional(),
    category: z.string().optional(),
  }),
});

export const collections = { posts, projects, gallery };
