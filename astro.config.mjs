import { defineConfig } from 'astro/config';

export default defineConfig({
  // Change this to https://carsonnovak.com when the site moves there.
  site: 'https://jombo.dev',
  // Code blocks use the dark box from the site's own CSS.
  markdown: { syntaxHighlight: false },
});
