#!/usr/bin/env python3
"""AI/human CLI for this site. Single source of truth: data/profile.json + data/stories.json.

Examples:
  python3 scripts/ai_update.py validate
  python3 scripts/ai_update.py add-story --title "My story" --body "..." --tags research,life
  python3 scripts/ai_update.py update-field identity.headline "Junior Engineer & AI/ML Researcher"
  python3 scripts/ai_update.py generate-cv --variant cse --format md
  python3 scripts/ai_update.py rebuild-ai-files
After editing: git add -A && git commit -m "..." && git push  (GitHub Pages redeploys automatically)
"""
import argparse, datetime, hashlib, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILE = ROOT/"data/profile.json"; STORIES = ROOT/"data/stories.json"
FORBIDDEN_HASHES = ['e4ffdf3fc619534dd1801845217df0555eada9c6f1d95940774d7ffaa721dd06', 'ef9db186772628978ef5a6d559491ab35236481488f1b610c09fba85426f6c4a', '45ab49339dc08eef816480e1cb323b5c2e654017ba98d85ce4f98f6f4d383280', '16d5e9d95d931d4f9eff2faccbca6f1bb1028183b1560264c5419129de0b65fb', 'e9886ffe7ae2856d1c9d6d29da04b75528a22b1970a2a798f7d30b30b0871163', '08dbbcc659eaf76ea5b84889444ece3a10268fcf6ab5649203749443e7fbae06']  # sha256 of private values; literals must never be committed
