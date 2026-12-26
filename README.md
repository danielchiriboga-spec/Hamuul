# Hamuul — Sistema Operativo de Control, Seguridad y Memoria para Agentes IA

[![Hamuul CI](https://github.com/danielchiriboga-spec/Hamuul/actions/workflows/ci.yml/badge.svg)](https://github.com/danielchiriboga-spec/Hamuul/actions/workflows/ci.yml)
[![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/runtime%20deps-0%20(stdlib)-2ea44f)](./hamuul.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

**Hamuul** es un harness autónomo, ligero (`0` dependencias externas en runtime) y fail-closed para operar agentes de IA en Antigravity (Windows 11 / PowerShell 5.1 / Python 3.12). Combina una constitución compacta (`< 550` tokens), una aduana mecánica `PreToolUse` (*allowlist-first*), redacción DLP anti-PII/secretos, memoria viva indexada en SQLite FTS5 y verificación continua 7/7.

---

## Los 9 Espíritus de Hamuul

| Comando | Espíritu / Entidad | Forma / Rol | Responsabilidad en el Sistema |
| :--- | :--- | :--- | :--- |
| **`hamuul`** | **Hamuul** | Archidruida (Núcleo) | Orquestador central, `GEMINI.md` y punto de entrada único (`harness-router`, selector de modos y Swarm acotado). |
| **`hamuul ursoc`** | **Ursoc** | Forma de Oso (Guardián) | Seguridad mecánica `PreToolUse` (`guard.py` allowlist-first, normalización Win32/NT/ADS/hardlinks, auditoría SHA-256), DLP (`pii_guard.py`) y frontera `~\.secrets`. |
| **`hamuul ashamane`** | **Ashamane** | Forma Felina (Feral) | Ejecución directa rápida (*Fast-Path*), linting (`ruff`), poda mínima en 5 pasos (`harness-minimal-core`) y regla *Stop-Loss* a 2 fallos. |
| **`hamuul ghanir`** | **G'Hanir** | Árbol Madre (Restauración) | Monitoreo de salud 7/7 (`check_all.py`), rotación automática de logs, auto-reparación de índices corruptos y recuperación (`harness-unstuck`). |
| **`hamuul elune`** | **Elune** | Lechúcico Lunar (Equilibrio) | Inteligencia y gobernanza: auditoría previa *Elephant-Goldfish* (`governance-egm`), planificación, *Tree of Thoughts* y gestión de plugins `customization://`. |
| **`hamuul anzu`** | **Anzu** | Forma de Vuelo Presto | Distribución portable, instalador automático (`install.ps1`), portabilidad multi-entorno y CI en GitHub Actions. |
| **`hamuul malorne`** | **Malorne** | Ciervo Blanco (Terrestre) | Memoria viva (`EXPERIENCE.md`), índice atómico local SQLite FTS5 BM25 (`knowledge_index.py`) y bóveda de skills bajo demanda (`skill-vault`). |
| **`hamuul tortolla`** | **Tortolla** | Antiguo Tortuga | Snapshots Git, respaldo de estado y ventana temporal de mantenimiento (`.governance_lease` <= 15 min). |
| **`hamuul ysera`** | **Ysera** | Sueño Esmeralda | Suite adversarial de 47 tests (`test_guard.py`, `test_pii.py`), canario real externo 6/6, evals Promptfoo (`global` + `actions`) y simulaciones *dry-run*. |

---

## Instalación Rápida (Windows 11 / PowerShell 5.1)

```powershell
git clone <URL_DE_TU_REPO> hamuul
cd hamuul
.\install.ps1
```

El instalador:
1. Detecta la ruta absoluta real de `python.exe` (evita el vector `python.cmd` en `cmd.exe`).
2. Copia el núcleo y las 11 skills portables en `~\.gemini`.
3. Genera `config/hooks.json` en UTF-8 sin BOM.
4. Crea `~\.secrets` con ACL NTFS exclusiva para tu usuario.
5. Ejecuta `check_all.py` y exige **7/7 PASS**.

---

## Uso del CLI

```powershell
python hamuul.py status              # Muestra los 9 espíritus y su función
python hamuul.py ghanir              # Ejecuta la compuerta fail-closed 7/7
python hamuul.py ursoc               # Ejecuta la suite de seguridad del guardián
python hamuul.py malorne --build     # Reconstruye el índice atómico SQLite FTS5
python hamuul.py malorne --query "Vercel"
python hamuul.py ysera               # Ejecuta los 47 tests adversariales
python hamuul.py ysera validate      # Valida las 2 suites de Promptfoo
python hamuul.py tortolla lease 10   # Activa ventana temporal de mantenimiento (10 min)
```

---

## Compuerta de Verificación (7/7 Fail-Closed)
1. **Higiene Global y Portabilidad:** `GEMINI.md < 550` tokens, `EXPERIENCE.md <= 150L/15KB`, 11 skills con YAML válido, esquema `hooks.json`, `0` rutas de usuario hardcodeadas.
2. **Imports Autónomos:** `pii_guard`, `knowledge_index`, `guard` sin dependencias externas.
3. **47 Pruebas Adversariales:** cobertura de bypasses Win32/NT/ADS/PSDrives/Git, concurrencia SHA-256, rotación única, lease temporal, secretos AWS/PEM/JWT y PII con nonce.
4. **Canario Real `PreToolUse`:** 6 probes ejecutando el comando real de `hooks.json` desde un directorio temporal externo.
5. **Knowledge Graph Atómico + FTS5:** build con lock exclusivo + verificación de integridad + query BM25 real.
6. **Ruff Linter:** `0` errores sobre todo el código Python.
7. **Gitleaks:** `0` secretos en todos los archivos versionados.
