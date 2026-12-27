---
name: harness-unstuck
description: >-
  Practical unblocking and graceful degradation (Plan B / C) for Hamuul. When a
  route hits a real constraint (missing local CLI, user away from PC/on mobile,
  rate-limited API, or disabled plugin), immediately proposes 2-3 legitimate
  working alternatives in 1 click without giving up or bypassing security.
---

# `harness-unstuck` — Practical Plan B & Graceful Degradation

**Core principle (*Block != End of Task*):** never reply simply *"it can't be done"* when a tool is missing, the user is working remotely from mobile, or a primary path fails.

---

## 1. Unbreakable Security Boundary
- Propose **only legitimate alternatives**.
- **Never** bypass access controls, permissions, authentication, payment gates, or CAPTCHAs, and **never** fabricate unverified data to simulate progress.

---

## 2. Quick Unblocking Matrix (Plan B / Plan C)

| Real Constraint Detected | Immediate Practical Alternatives |
| :--- | :--- |
| **Missing local CLI/binary** (`ffmpeg`, `yt-dlp`, `ghidra`, etc.) | 1) Solve with active tools (multimodal `read_file`, `gemini-api`, `search_web`, stdlib Python). 2) Offer a clean 1-command install if appropriate. 3) Cloud/mobile relay. |
| **User away from PC / on mobile** | Never demand complex desktop workflows. Propose fast relays: paste summary from the mobile **Gemini** app, upload a file/screenshot via **Google Drive** (`gdrive`) or **Gmail** (`gmail`) — if disabled, link `customization://<dir>` first to enable it — and offer next steps via 1-click `ask_question`. |
| **Rate-limited / saturated API (`429`/`503`)** | Prioritize local deterministic execution (Python/SQLite/scripts) or smaller batches before falling back to an available alternative model. |
| **Disabled plugin or unauthenticated service** | Provide a direct `[Plugin](customization://<dir>)` link to enable it live without restarting + offer an alternative path that does not depend on that plugin. |
| **Technical contradiction ("improving X worsens Y")** | Apply First Principles (`harness-minimal-core`) or invoke `egm-inventive-catalyst` (TRIZ) before dropping the goal. |

---

## 3. Mandatory Format on Any Block
1. **Honest diagnosis (1 sentence):** which real constraint blocks Route A.
2. **2-3 practical routes (Plan B / C) via 1-click `ask_question`:** ordered from lowest to highest friction so the user chooses without extra typing.
