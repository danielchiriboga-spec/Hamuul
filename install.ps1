<#
.SYNOPSIS
    Instalador portable de Hamuul para Windows 11 (PowerShell 5.1 + Antigravity).
.DESCRIPTION
    Copia el protocolo Hamuul a %USERPROFILE%\.gemini, configura hooks.json con la ruta
    absoluta de python.exe (UTF-8 sin BOM), crea %USERPROFILE%\.secrets con ACL NTFS
    exclusiva del usuario actual y verifica 7/7 compuertas con check_all.py.
#>
$ErrorActionPreference = "Stop"

$src = Split-Path -Parent $MyInvocation.MyCommand.Path
$dst = Join-Path $env:USERPROFILE ".gemini"
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

Write-Host "[ANZU] Instalando Hamuul en $dst ..." -ForegroundColor Cyan

# 1. Resolver ruta absoluta de python.exe (evita secuestro python.cmd en cmd.exe)
$pyExe = (Get-Command python.exe -ErrorAction Stop).Source
Write-Host "[URSOC] Python absoluto detectado: $pyExe" -ForegroundColor Green

# 2. Respaldar instalacion previa si existen config\skills o harness2 en $dst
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
    Write-Host "[TORTOLLA] Respaldo previo creado en $backupDir" -ForegroundColor Yellow
}

# 3. Crear estructura destino y copiar archivos base sin sobrescribir secretos ni config.json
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

# 3. Escribir config\hooks.json en UTF-8 sin BOM con ruta absoluta de python.exe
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

# 4. Crear frontera de secretos %USERPROFILE%\.secrets con ACL NTFS exclusiva
$secretsDir = Join-Path $env:USERPROFILE ".secrets"
New-Item -ItemType Directory -Path $secretsDir -Force | Out-Null
& icacls $secretsDir /inheritance:r /grant:r "$($env:USERNAME):(OI)(CI)F" | Out-Null
Write-Host "[URSOC] Frontera $secretsDir protegida con ACL NTFS exclusiva." -ForegroundColor Green

# 5. Ejecutar compuerta fail-closed 7/7
Write-Host "[GHANIR] Ejecutando verificacion integral 7/7..." -ForegroundColor Cyan
& $pyExe (Join-Path $dst "harness2\check_all.py")
if ($LASTEXITCODE -ne 0) {
    throw "check_all.py fallo con codigo $LASTEXITCODE"
}
Write-Host "[HAMUUL] Instalacion completada y verificada (7/7 PASS)." -ForegroundColor Green
