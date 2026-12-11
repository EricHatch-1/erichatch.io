# Start here

This vault is the website. Anything you put in `content/` and sync goes live at the site address. Everything else stays off the site.

## How publishing works

- `content/` is the publish folder. Notes here become pages.
  - `content/index.md` is the home page.
  - `content/about.md` is the About page.
  - `content/posts/` holds blog posts.
  - `content/projects/` holds project pages.
  - `content/attachments/` holds images. Only images a published page uses get copied to the site.
- `templates/` never publishes.
- This repo is public on GitHub, so anything in this vault can be read there, drafts included. Keep private notes in a separate vault.
- A note with `draft: true` at the top stays off the site even inside `content/`. New posts from the templates start as drafts. Delete that line or set it to `false` to publish.
- Each sync (a git push) rebuilds the site automatically. It's usually live a minute or two later.

## Writing a post on your phone

1. Open the command palette and pick **Templates: Insert template** in a new note in `content/posts/`, then choose **Post**.
2. Write. Set `draft: false` when it's ready.
3. Run **Obsidian Git: Commit-and-sync** (or let auto sync do it).

## Linking

Use normal Obsidian links like `[[My post]]`. Images pasted into a note land in `content/attachments/`.
