# portfolio

My site: notes, projects and drawings. Built with [Astro](https://astro.build) from Markdown files.

## Add a post

Create `src/content/posts/my-post.md`:

```
---
title: "My post"
date: 2026-12-25
excerpt: "One line for the list page (optional)"
tags: ["homelab"]
---

Text goes here.
```

The file name becomes the address: `/posts/my-post`. Projects and gallery items work the same way in their own folders. Images for posts go in `public/images/` and are used as `![description](/images/file.png)`.

## Run it locally

```
npm install
npm run dev
```

Pushing to `main` builds the site and puts the finished files on the `live` branch.
