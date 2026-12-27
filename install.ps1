<#
.SYNOPSIS
    Portable Hamuul installer for Windows 11 (PowerShell 5.1 + Antigravity).
.DESCRIPTION
    Backs up any existing installation, copies Hamuul into %USERPROFILE%\.gemini,
    writes hooks.json with the absolute python.exe path (UTF-8 without BOM),
    creates %USERPROFILE%\.secrets with user-only NTFS ACL, and verifies 7/7 gates.
#>
$ErrorActionPreference = "Stop"

$src = Split-Path -Parent $MyInvocation.MyCommand.Path
$dst = Join-Path $env:USERPROFILE ".gemini"
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

Write-Host "[ANZU] Installing Hamuul into $dst ..." -ForegroundColor Cyan

# 1. Resolve absolute python.exe path (prevents python.cmd hijacking in cmd.exe)
$pyExe = (Get-Command python.exe -ErrorAction Stop).Source
Write-Host "[URSOC] Resolved absolute Python: $pyExe" -ForegroundColor Green

# 2. Back up previous installation if config\skills or harness2 already exist
$existingSkills = Join-Path $dst "config\skills"
$existingH2 = Join-Path $dst "harness2"
if ((Test-Path $existingSkills) -or (Test-Path $existingH2)) {
    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $backupDir = Join-Path $dst "backups\pre-install-$stamp"
    New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
    foreach ($rel in @("GEMINI.md", "hamuul.py", "config\hooks.json", "config\skills", "harness2")) {
        $p = Join-Path $dst $rel
        if (Test-Path $p) {
            $bDst = Join-Path $backupDir $rel
            New-Item -ItemType Directory -Path (Split-Path $bDst -Parent) -Force | Out-Null
            Copy-Item $p $bDst -Recurse -Force
        }
    }
    Write-Host "[TORTOLLA] Previous backup created at $backupDir" -ForegroundColor Yellow
}

# 3. Create target directories and copy core files without overwriting secrets or config.json
$dirs = @("config\skills", "harness2\hooks", "harness2\tests")
foreach ($d in $dirs) {
    New-Item -ItemType Directory -Path (Join-Path $dst $d) -Force | Out-Null
}

Copy-Item (Join-Path $src "GEMINI.md") (Join-Path $dst "GEMINI.md") -Force
Copy-Item (Join-Path $src "hamuul.py") (Join-Path $dst "hamuul.py") -Force

if (-not (Test-Path (Join-Path $dst "config\EXPERIENCE.md"))) {
    Copy-Item (Join-Path $src "config\EXPERIENCE.md") (Join-Path $dst "config\EXPERIENCE.md") -Force
}

Copy-Item (Join-Path $src "config\skills\*") (Join-Path $dst "config\skills") -Recurse -Force
Copy-Item (Join-Path $src "harness2\*") (Join-Path $dst "harness2") -Recurse -Force

# 4. Write config\hooks.json in UTF-8 without BOM using absolute python.exe path
$pyEsc = $pyExe.Replace('\', '\\')
$hooksJson = @"
{
  "harness-guard": {
    "PreToolUse": [
      {
        "matcher": ".*",
        "hooks": [
          {
            "type": "command",
            "command": "\"$pyEsc\" -X utf8 \"%USERPROFILE%\\.gemini\\harness2\\hooks\\guard.py\"",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
"@
[System.IO.File]::WriteAllText((Join-Path $dst "config\hooks.json"), $hooksJson + "`n", $utf8NoBom)

# 5. Create %USERPROFILE%\.secrets boundary with user-only NTFS ACL
$secretsDir = Join-Path $env:USERPROFILE ".secrets"
New-Item -ItemType Directory -Path $secretsDir -Force | Out-Null
& icacls $secretsDir /inheritance:r /grant:r "$($env:USERNAME):(OI)(CI)F" | Out-Null
Write-Host "[URSOC] Secret boundary $secretsDir protected with exclusive NTFS ACL." -ForegroundColor Green

# 6. Run 7/7 fail-closed verification gate
Write-Host "[GHANIR] Running 7/7 verification gate..." -ForegroundColor Cyan
& $pyExe (Join-Path $dst "harness2\check_all.py")
if ($LASTEXITCODE -ne 0) {
    throw "check_all.py failed with exit code $LASTEXITCODE"
}
Write-Host "[HAMUUL] Installation complete and verified (7/7 PASS)." -ForegroundColor Green
