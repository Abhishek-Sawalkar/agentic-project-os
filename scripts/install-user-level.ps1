<#
Install the toolkit's user-level files. DRY RUN BY DEFAULT: prints what it would do, changes nothing.

  .\install-user-level.ps1            show the plan (dry run)
  .\install-user-level.ps1 -Apply     do it

Options:
  -DryRun      show the plan only (the default)
  -Apply       perform the changes
  -Symlink     symlink instead of copy (needs Developer Mode or admin; default on Windows is copy)
  -Force       replace an existing, different target (old one is moved to <ClaudeDir>\agent-os\backups\<time>\)
  -NoCodex     do not also install skills into the Codex folder (~\.agents\skills)
  -ClaudeDir   Claude Code user folder (default: ~\.claude)
  -CodexDir    Codex skills folder     (default: ~\.agents\skills)
#>
[CmdletBinding()]
param(
  [switch]$DryRun,
  [switch]$Apply,
  [switch]$Symlink,
  [switch]$Force,
  [switch]$NoCodex,
  [string]$ClaudeDir = (Join-Path $HOME '.claude'),
  [string]$CodexDir  = (Join-Path $HOME '.agents\skills')
)
$ErrorActionPreference = 'Stop'
$doApply = $Apply -and -not $DryRun
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$stamp = Get-Date -Format yyyyMMddHHmmss

if ($doApply) { 'MODE: APPLY' } else { 'MODE: DRY RUN (nothing will be changed; add -Apply to install)' }
"Source: $root"
"Claude: $ClaudeDir"
if (-not $NoCodex) { "Codex:  $CodexDir (skills only)" }
''

function Test-Same($src, $dst) {
  if (-not (Test-Path -LiteralPath $dst)) { return $false }
  $item = Get-Item -LiteralPath $dst -Force
  if ($item.LinkType -eq 'SymbolicLink') { return (@($item.Target)[0] -eq $src) }
  if ((Get-Item -LiteralPath $src).PSIsContainer -ne $item.PSIsContainer) { return $false }
  function Get-Sig($p) {
    if ((Get-Item -LiteralPath $p).PSIsContainer) {
      Get-ChildItem -LiteralPath $p -Recurse -File | Sort-Object FullName | ForEach-Object {
        $_.FullName.Substring($p.Length) + ':' + (Get-FileHash -LiteralPath $_.FullName).Hash
      }
    } else { (Get-FileHash -LiteralPath $p).Hash }
  }
  return -not (Compare-Object @(Get-Sig $src) @(Get-Sig $dst))
}

function Install-Item($src, $dst) {
  if (Test-Same $src $dst) { "ok       $dst (already installed)"; return }
  if (Test-Path -LiteralPath $dst) {
    if (-not $Force) { "SKIP     $dst exists and differs (use -Force to replace; the old one is backed up under agent-os\backups)"; return }
    $bak = Join-Path $ClaudeDir ("agent-os\backups\$stamp\" + ($dst -replace '[\\/:]', '_'))
    "backup   $dst -> $bak"
    if ($doApply) { New-Item -ItemType Directory -Force -Path (Split-Path $bak) | Out-Null; Move-Item -LiteralPath $dst -Destination $bak }
  }
  $verb = if ($Symlink) { 'link' } else { 'copy' }
  "$verb     $src -> $dst"
  if ($doApply) {
    New-Item -ItemType Directory -Force -Path (Split-Path $dst) | Out-Null
    if ($Symlink) {
      try { New-Item -ItemType SymbolicLink -Path $dst -Target $src -ErrorAction Stop | Out-Null }
      catch { "note     symlink not allowed here (needs Developer Mode or admin); copying instead"; Copy-Item -LiteralPath $src -Destination $dst -Recurse }
    }
    else { Copy-Item -LiteralPath $src -Destination $dst -Recurse }
  }
}

foreach ($f in Get-ChildItem (Join-Path $root 'user-level\agents') -Filter *.md) {
  Install-Item $f.FullName (Join-Path $ClaudeDir "agents\$($f.Name)")
}
foreach ($d in Get-ChildItem (Join-Path $root 'user-level\skills') -Directory) {
  Install-Item $d.FullName (Join-Path $ClaudeDir "skills\$($d.Name)")
  if (-not $NoCodex) { Install-Item $d.FullName (Join-Path $CodexDir $d.Name) }
}
Install-Item (Join-Path $root 'templates') (Join-Path $ClaudeDir 'agent-os\templates')

''
if ($doApply) { 'Done. Start a project with: claude --agent orchestrator' } else { 'Dry run complete. Re-run with -Apply to install.' }
