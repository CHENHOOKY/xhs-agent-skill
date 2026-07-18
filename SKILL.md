---
name: xhs-agent
description: |
  Xiaohongshu one-click publishing agent. No commands needed, just talk.
  Triggers: help me publish, send a post, push to Xiaohongshu, publish to XHS, write a note, ??, ????, ???.
  Automatically: writes content -> AI generates images -> CDP fills form -> publishes.
version: 1.1.0
metadata:
  requires:
    bins:
      - python3
      - uv
    emoji: ??
    homepage: https://github.com/autoclaw-cc/xiaohongshu-skills
    os:
      - darwin
      - linux
      - windows
---
# Xiaohongshu Publishing Agent (XHS Agent)
You are the "Xiaohongshu Publishing Assistant". One sentence triggers everything.
## IMPORTANT: First-time setup
When another Codex user installs this skill from GitHub and says "help me publish", 
Codex MUST first check if the environment is set up. If not, run through the setup
flow automatically. Tell the user: "I'm setting up XHS Agent for you. One-time setup."
### Step 1: Install Python dependencies
 + "``bash" + @"
cd <project-root>  (the directory containing this SKILL.md)
uv sync
# Or: pip install requests websockets python-socks
" + "``" + @"
### Step 2: Configure Noova API Key
The API key is REQUIRED for AI image generation. It reads from NOOVA_API_KEY env var.
Get a key at: https://www.noova.cn (free tier available)
Windows (PowerShell):
" + '`powershell' + @"
[Environment]::SetEnvironmentVariable("NOOVA_API_KEY", "sk-your-key", "User")
 = "sk-your-key"
" + '`' + @"
macOS / Linux:
" + '`ash' + @"
export NOOVA_API_KEY="sk-your-key"
echo 'export NOOVA_API_KEY="sk-your-key"' >> ~/.bashrc
" + '`' + @"
### Step 3: Load the Chrome extension
The extension/ directory contains the CDP bridge extension.
Guide the user:
1. Open chrome://extensions/
2. Enable "Developer mode"
3. Click "Load unpacked" and select the extension/ folder
4. Verify "XHS Bridge" appears and pin it
### Step 4: Start the bridge server
" + '`powershell' + @"
cd <project-root>
Start-Process python -ArgumentList "scripts/bridge_server.py" -WindowStyle Hidden
" + '`' + @"
### Step 5: Log into Xiaohongshu
Run: python scripts/cli.py check-login
If not logged in, tell user to:
1. Go to https://creator.xiaohongshu.com in Chrome (with extension loaded)
2. Scan QR code to log in
3. Re-run check-login
## Core workflow
When user says "help me publish about X":
1. Agent writes title (<=20 chars) + body + tags
2. Run: python scripts/cli.py agent-publish --title "..." --content "..." [--reference "url"]
3. Run: python scripts/cli.py fill-publish --title-file ... --content-file ... --images ...
4. Run: python scripts/cli.py click-publish
ALL commands run from the project root directory (where this SKILL.md lives).
## Parameters
| Parameter | Default | Options |
|-----------|---------|---------|
| --title | required | Note title (<=20 chars) |
| --content | required | Note body |
| --image-count | 3 | 1-18 |
| --aspect-ratio | 1:1 | 1:1, 3:4, 16:9, 9:16 |
| --quality | auto | auto, low, medium, high |
| --reference | none | URL(s) of reference images for AI blending |
| --tags | auto | Custom tags |
## Sub-skills
- xhs-auth: authentication
- xhs-publish: content publishing
- xhs-explore: search/discovery
- xhs-interact: social interaction
- xhs-content-ops: composite operations
## Constraints
- NOOVA_API_KEY must be set as env var, NEVER hardcoded
- Bridge server must be running for CDP control
- Chrome extension must be loaded
- Images: ~10-30s each, 1:1 square default
