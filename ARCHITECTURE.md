# Architecture decision — AI-integrated, data-driven, deliberately simple

**Decision: vanilla static HTML/CSS/JS on GitHub Pages + JSON single source of truth + llms.txt/Markdown for read-only AI + CLI/MCP for write-capable AI. No framework, no server, no database, no API keys in the browser.**

## Why not Next.js / React / Rust?
- GitHub Pages serves static files only. Next.js would ship ~85 KB+ of React runtime (or need a separate host for SSR) to render text and links — slower, more to maintain, zero user benefit here.
- Rust/WASM solves compute problems this site doesn't have; it would make text edits *harder* for an AI, not easier.
- The requirement is "text elements changeable with data" + "AI can connect easily and it always works". That is a **data + interface** problem, not a framework problem. JSON + Markdown are the formats every AI (Gemini, Muse, ChatGPT) already reads/writes perfectly, with no build step to break.

## How it works
```
data/profile.json ──┬─> index.html (baked fallback + JS enhancement)
data/stories.json ──┤─> /cv/ builder (EEE/CSE/Bank, print-PDF, .md/.json download)
data/publications.json (weekly GitHub Action: ORCID -> OpenAlex, DOI denylist)
                    └─> scripts/ai_update.py rebuilds llms.txt + ai/profile.md
AI read:  /llms.txt · /ai/profile.md · /data/profile.json   (any web AI, no auth)
AI write: mcp/server.py (local clone, or GitHub Contents API with env token)
          or scripts/ai_update.py CLI, then commit+push -> Pages redeploys
```
- **Tell a story -> site updates:** owner tells AI the story; AI calls MCP `add_story` (or CLI); validation runs; commit; Pages redeploys; homepage Stories section renders `stories.json`. Empty state is honest until then — no fabricated stories.
- **Create a CV:** `/cv/` renders variants from `profile.json`; MCP `generate_cv_data` / CLI `generate-cv` produce Markdown an AI can tailor. Update data once, all CVs follow.
- **Show vs hidden:** everything in this repo is public. `ai_context` in profile.json is AI guidance (disambiguation, unconfirmed items, tone) that humans don't see rendered — but it is **not secret**. Phone/private emails/passwords/tokens must never enter the repo; the CLI/MCP validator rejects known private values and the namesake QPAIN paper as a publication.
- **No chat widget:** a browser chatbot needs a backend + API key; putting a key in client JS leaks it. If wanted later, add a small serverless proxy (e.g. Cloudflare Worker) — deliberately out of scope for "not complicated, always works".
- **Auto-update:** weekly Action syncs publications/citations/repos (ORCID canonical; Scholar has no official API and bars automated access — link only). New publications still need human review via the DOI denylist/allowlist logic.
- **Archive:** previous site frozen at `/archive/2026/` (noindex, banner, phone/WhatsApp stripped); old section URLs redirect there.
