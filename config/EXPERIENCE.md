# Global Experience Memory (Hamuul — Episodic Log)
Verified universal technical lessons and winning patterns. The agent proposes a diff and writes only with human approval (`guard.py` / `force_ask`). When exceeding `150` lines or `15 KB`, archive older entries in `EXPERIENCE_ARCHIVE.md`.

## Verified Lessons Log
- **[plugin-on-demand-catalog]:** When a task requires a disabled plugin (Vercel, Supabase, Canva, Context7, Workspace, or others), offer to enable it live via `customization://<dir>` and remind the user to disable it afterward.

## Winning Patterns
- **[allowlist-first-hook]:** On Windows/PowerShell 5.1 never rely on regex denylists for shell commands; allow only known read-only/verification commands and require `force_ask` for everything else, backed by a real external-CWD canary in `check_all.py`.
