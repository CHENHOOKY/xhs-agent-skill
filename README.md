# XHS Agent ? Xiaohongshu One-Click Publishing Agent for Codex
> **"Help me publish about X"** ? one sentence, and the agent automatically writes content, generates AI images, fills the Xiaohongshu publish form, and publishes. No commands needed.
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Codex Ready](https://img.shields.io/badge/Codex-Ready-green.svg)](SKILL.md)
---
## What This Is
A complete Codex agent that automates the entire Xiaohongshu (???) publishing workflow:
1. **Write** compelling notes in natural Xiaohongshu style
2. **Generate** matching AI images via gpt-image-2 (with optional logo/reference blending)
3. **Fill** the publish form automatically via CDP browser automation
4. **Publish** with a single click
Built for and tested with Codex. Just share the GitHub link - Codex reads the SKILL.md and does the rest.
---
## For the Next Person (Sharing)
Send them this GitHub link:
`
https://github.com/CHENHOOKY/xhs-agent-skill
`
They paste it into Codex and say:
> "Install this skill from https://github.com/CHENHOOKY/xhs-agent-skill and set it up."
Codex will:
1. Install the skill via skill-installer
2. Read SKILL.md
3. Run through the one-time setup:
   - Install Python dependencies (uv sync)
   - Guide user to set NOOVA_API_KEY (from https://www.noova.cn)
   - Guide user to load the Chrome extension (extension/)
   - Start the bridge server
   - Verify Xiaohongshu login
4. Report "XHS Agent is ready!"
From then on, just say "help me publish about [topic]" and it works.
---
## Architecture
"+ '`' + @"
One sentence trigger
        |
        v
  SKILL.md (read by Codex)
        |
        v
  cli.py agent-publish  --?  image_generator.py  --?  Noova API (gpt-image-2)
        |                          |
        v                          v
  xhs_agent.py              AI generated images
        |
        v
  cli.py fill-publish
        |
        v
  CDP Bridge (WebSocket)  ??  Chrome Extension (XHS Bridge)
        |
        v
  Xiaohongshu Creator Page (???? + ??)
" + '`' + @"
## Quick Start (Local)
### Prerequisites
- Python 3.11+
- Chrome browser
- A Xiaohongshu account
- A Noova API key ? [Get one at noova.cn](https://www.noova.cn)
### One-time Setup
"+ '`ash' + @"
# 1. Clone
git clone https://github.com/CHENHOOKY/xhs-agent-skill.git
cd xhs-agent-skill
# 2. Install dependencies
uv sync
# Or: pip install requests websockets python-socks
# 3. Set API key (NEVER hardcoded in source)
# Windows:
 = "sk-your-key"
# macOS/Linux:
export NOOVA_API_KEY="sk-your-key"
# 4. Load Chrome extension
# Open chrome://extensions/ ? Developer mode ? Load unpacked ? select extension/ folder
# Or run: launch_chrome.bat (Windows)
# 5. Start bridge server
python scripts/bridge_server.py
# 6. Verify login
python scripts/cli.py check-login
" + '`' + @"
### Usage
" + '`ash' + @"
# One-click publish
python scripts/cli.py agent-publish \
  --title "My Note Title" \
  --content "Body text with #tags"
# With reference image (logo blending)
python scripts/cli.py agent-publish \
  --title "Brand Post" \
  --content "Body text" \
  --reference "https://your-cdn.com/logo.png"
# Fill form
python scripts/cli.py fill-publish \
  --title-file /tmp/title.txt \
  --content-file /tmp/content.txt \
  --images img1.png img2.png img3.png
# Click publish
python scripts/cli.py click-publish
" + '`' + @"
### Parameters
| Parameter | Default | Description |
|-----------|---------|-------------|
| --title | required | Note title (<=20 chars) |
| --content | required | Note body |
| --image-count | 3 | Number of images (1-18) |
| --aspect-ratio | 1:1 | Image ratio: 1:1, 3:4, 16:9, 9:16 |
| --quality | auto | Generation quality: auto, low, medium, high |
| --reference | none | Reference image URL(s) for AI blending |
| --tags | auto-extract | Custom hashtag list |
---
## Project Structure
"+ '`' + @"
xhs-agent-skill/
??? SKILL.md                  # Codex reads this - triggers + setup instructions
??? README.md                 # You're reading this
??? extension/                # Chrome Manifest V3 extension (CDP bridge)
?   ??? background.js         # Service worker - WebSocket client
?   ??? content.js            # Injected into Xiaohongshu pages
?   ??? interceptor.js        # XHR/logging interceptor
?   ??? manifest.json         # Extension manifest
?   ??? popup.html/js         # Extension popup UI
??? scripts/
?   ??? cli.py                # ?? Main CLI: agent-publish, fill-publish, click-publish
?   ??? xhs_agent.py          # Content analysis + image prompt generation
?   ??? image_generator.py    # Noova API wrapper (async submit + poll + download)
?   ??? bridge_server.py      # WebSocket relay between CLI and extension
?   ??? image_downloader.py   # Image URL downloader
?   ??? xhs/                  # Core modules
?       ??? bridge.py         # CDP client (navigate, evaluate, click, type, upload)
?       ??? cdp.py            # Low-level CDP protocol
?       ??? publish.py        # Publish form automation (Quill editor, tags, upload)
?       ??? selectors.py      # CSS selectors for Xiaohongshu UI
?       ??? login.py          # Login + QR code flow
?       ??? ...               # More utilities
??? skills/                   # Sub-skills
?   ??? xhs-publish/SKILL.md  # Publishing logic
?   ??? xhs-auth/SKILL.md     # Authentication
?   ??? xhs-explore/SKILL.md  # Search & discovery
?   ??? xhs-interact/SKILL.md # Social interaction
?   ??? xhs-content-ops/SKILL.md # Operations
??? launch_chrome.bat         # One-click Chrome + extension launcher
" + '`' + @"
---
## API Key Security
**All API keys are read from environment variables. Nothing is hardcoded.**
| Variable | Required | Where to get |
|----------|----------|--------------|
| NOOVA_API_KEY | Yes (for image generation) | https://www.noova.cn |
The rest of the workflow (content writing, browser automation, publishing) works without any API key.
---
## How It Works
### Browser Control (CDP Bridge)
"+ '`' + @"
????????????    WebSocket     ????????????????    Chrome API    ????????????????
?  CLI.py  ? ???????????????? ? Bridge Server ? ??????????????? ?   Extension  ?
? (Python) ?   ws://:9333     ?  (Python)     ?   chrome.debug  ?  (JS, MV3)   ?
????????????                  ????????????????                 ????????????????
                                                                      ?
                                                              ?????????????????
                                                              ? ??? Creator ?
                                                              ?   (Browser)    ?
                                                              ?????????????????
" + '`' + @"
### Image Generation
The agent uses [Noova](https://www.noova.cn)'s API wrapping gpt-image-2:
1. Submit prompt ? get task ID
2. Poll for completion (~10-30 seconds)
3. Download the generated image
4. Optionally blend reference images (logos, style references)
---
## License
MIT ? see [LICENSE](LICENSE)
## Credits
Built by [CHENHOOKY](https://github.com/CHENHOOKY). Forked from [autoclaw-cc/xiaohongshu-skills](https://github.com/autoclaw-cc/xiaohongshu-skills).
---
**Questions?** Open an issue or just ask Codex ? it knows how to set this up.
