// Doppio poster entry — program/v1 (Node 22, standard library only).
//
// The entry itself is the X post: this program only hands the post's
// address to the house by copying POST.json from the repository root
// into /output, where the gate reads it. Nothing else it writes is
// scored — the house reads the post's counts straight from X.
//
// Local run: mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

const src = join(BOT_DIR, 'POST.json');
const post = JSON.parse(readFileSync(src, 'utf8'));
// The gate only accepts an x.com (or twitter.com) status URL with a
// numeric id; anything else is refused as invalid, so fail loudly here
// instead of handing the house a bad address.
const m = typeof post.url === 'string'
  ? post.url.match(/^https:\/\/(x\.com|twitter\.com)\/[^/]+\/status\/\d+/)
  : null;
if (!m) {
  console.error('POST.json does not name an x.com post URL');
  process.exit(1);
}

mkdirSync(OUTPUT_DIR, { recursive: true });
copyFileSync(src, join(OUTPUT_DIR, 'POST.json'));
console.log(`POST.json copied: ${post.url}`);
