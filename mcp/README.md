# MCP server — let an AI update this site

Zero dependencies (Python 3 stdlib). Tools: `get_profile`, `add_story`, `update_field`, `generate_cv_data`.

## Local mode (simplest, always works)
Clone the repo, point your AI client at the server, edit files, commit + push:

```json
{ "mcpServers": { "kibriya-site": {
  "command": "python3",
  "args": ["/path/to/saadkibriya.github.io/mcp/server.py"] } } }
```

## GitHub mode (AI publishes directly, no clone push)
Create a fine-grained GitHub token with **Contents: read/write on this repo only**, then:

```json
{ "mcpServers": { "kibriya-site": {
  "command": "python3",
  "args": ["/path/to/saadkibriya.github.io/mcp/server.py"],
  "env": { "GITHUB_TOKEN": "<token from your password manager>",
           "GITHUB_REPO": "saadkibriya/saadkibriya.github.io" } } } }
```

Writes commit to `main`; GitHub Pages redeploys in ~1 minute. Never commit the token.

## No MCP? Use the CLI or just the data
- CLI: `python3 scripts/ai_update.py add-story --title "..." --body "..."` then commit + push.
- Read-only AI (Gemini/ChatGPT web): give it https://saadkibriya.github.io/llms.txt or /ai/profile.md or /data/profile.json.
