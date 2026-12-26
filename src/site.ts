import { getCollection } from 'astro:content';

// Footer links. Add a line here to show another one.
export const links = [
  { label: 'GitHub', url: 'https://github.com/carsonnovak' },
];

// Everything in a collection, newest first.
export async function newest<C extends 'posts' | 'projects' | 'gallery'>(name: C) {
  const items = await getCollection(name);
  return items.sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf());
}

export const day = (d: Date) => d.toISOString().slice(0, 10);
