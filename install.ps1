# Run as the Windows user who uses Codex.
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
if (-not [Environment]::Is64BitProcess) { throw 'Windows x64 is required.' }
$name = 'skydive-windows'
$root = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$root = [IO.Path]::GetFullPath($root)
$dest = Join-Path $root "tools\$name"
$skill = Join-Path $root "skills\$name\SKILL.md"
$sourceSkill = Join-Path $PSScriptRoot "skills\$name\SKILL.md"
$python = Join-Path $dest '.venv\Scripts\python.exe'
$server = Join-Path $dest 'server.py'
$helper = Join-Path $dest 'SkydiveInput.exe'

function Invoke-Checked {
    param([string]$Program)
    & $Program @args
    if ($LASTEXITCODE -ne 0) { throw "$Program failed (exit $LASTEXITCODE)." }
}

Write-Host '[1/4] Checking Codex and existing settings...'
$package = Get-AppxPackage OpenAI.Codex | Select-Object -First 1
if (!$package) { throw 'Install the ChatGPT desktop app with Skydive from Microsoft Store first.' }
if ($package.InstallLocation -notmatch '^C:\\Program Files\\WindowsApps\\OpenAI\.Codex_[\d.]+_x64__2p2nqsd0c76g0$') {
    throw 'The bridge requires the x64 Store app in C:\Program Files\WindowsApps.'
}
$codex = Join-Path $package.InstallLocation 'app\resources\codex.exe'
if (!(Test-Path -LiteralPath $codex)) { throw 'Bundled Codex CLI not found. Update the desktop app.' }
if (!(Test-Path -LiteralPath (Join-Path $package.InstallLocation 'app\resources\skydive\Skydive.exe'))) {
    throw 'Skydive.exe not found. Update the desktop app.'
}
[void][IO.Directory]::CreateDirectory($root)
$servers = (Invoke-Checked $codex mcp list --json | Out-String) | ConvertFrom-Json
$existing = $servers | Where-Object { $_.name -eq $name }
if ($existing -and ($existing.transport.command -ne $python -or $existing.transport.args -notcontains $server)) {
    throw "An existing $name MCP points elsewhere. Review it with codex mcp get $name. No changes made."
}
if ((Test-Path -LiteralPath $skill) -and
    [IO.File]::ReadAllText($skill) -cne [IO.File]::ReadAllText($sourceSkill)) {
    throw "A different Skill exists at $skill. Back it up and move it before installing."
}
if ((Test-Path -LiteralPath $dest) -and !(Test-Path -LiteralPath "$dest\.installer-v1")) {
    throw "Unmanaged directory exists at $dest. No changes made."
}
if (!(Test-Path -LiteralPath $dest)) {
    New-Item -ItemType Directory -Path $dest | Out-Null
    New-Item -ItemType File -Path "$dest\.installer-v1" | Out-Null
}
Write-Host '[2/4] Preparing an isolated Python environment...'
if (!(Test-Path -LiteralPath $python)) {
    $found = $false
    foreach ($candidate in 'py.exe','python.exe') {
        $app = Get-Command $candidate -ErrorAction SilentlyContinue
        if (!$app) { continue }
        $prefix = @()
        if ($candidate -eq 'py.exe') { $prefix = @('-3') }
        & $app.Source @prefix -c 'import sys; sys.exit(sys.version_info < (3,11) or sys.maxsize < 2**32)'
        if ($LASTEXITCODE -ne 0) { continue }
        Invoke-Checked $app.Source @prefix -m venv "$dest\.venv"
        $found = $true
        break
    }
    if (!$found) { throw 'Install 64-bit Python 3.11 or newer with pip and venv, then run Install.cmd again.' }
}
Invoke-Checked $python -I -m pip install --disable-pip-version-check --progress-bar off -r "$PSScriptRoot\requirements.txt"
Write-Host '[3/4] Building the helper and testing MCP without sharing the screen...'
Copy-Item -LiteralPath "$PSScriptRoot\server.py","$PSScriptRoot\Bridge.cs","$PSScriptRoot\build.ps1" -Destination $dest -Force
Push-Location -LiteralPath $dest
try {
    & .\build.ps1
    if (!(Test-Path -LiteralPath $helper)) { throw 'Missing SkydiveInput.exe' }
    Invoke-Checked $python -I -X utf8 "$PSScriptRoot\smoke_test.py" $server
} finally { Pop-Location }

Write-Host '[4/4] Registering MCP and installing the Skill...'
if (!$existing) {
    Invoke-Checked $codex mcp add $name -- $python -I -X utf8 $server
}
$registered = (Invoke-Checked $codex mcp get $name --json | Out-String) | ConvertFrom-Json
if ($registered.transport.command -ne $python -or $registered.transport.args -notcontains $server) {
    throw 'Unexpected MCP registration. Check the Codex configuration.'
}
if (!(Test-Path -LiteralPath $skill)) {
    New-Item -ItemType Directory -Path (Split-Path $skill) -Force | Out-Null
    Copy-Item -LiteralPath $sourceSkill -Destination $skill
}
if (!$registered.enabled) { Write-Warning 'The existing MCP is disabled. Its setting was preserved.' }
Write-Host "Installed in $dest"
Write-Host 'Restart Codex. Try $skydive-windows after completing Skydive setup.'
