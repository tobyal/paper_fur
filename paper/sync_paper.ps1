# Windows PowerShell 5.1+. SSH configuration and remote working directory are reused.
$ErrorActionPreference = 'Stop'
$paperDir = $PSScriptRoot
$projectDir = Split-Path -Parent $paperDir
$remoteScript = Join-Path $projectDir 'scripts\remote.ps1'
$sshHost = 'ubuntuA6000' # Same existing SSH alias as scripts/remote.ps1.
$utf8 = New-Object System.Text.UTF8Encoding($false)
$tempDir = $null
$remoteTemp = $null

function Invoke-Remote([string]$Command) {
    $output = & powershell.exe -NoProfile -File $remoteScript -Command $Command
    if ($LASTEXITCODE -ne 0) { throw "Remote step failed (exit $LASTEXITCODE). See the error above." }
    return ($output -join "`n")
}
function Send-File([string]$Source, [string]$Name) {
    & scp.exe -q -o BatchMode=yes -o StrictHostKeyChecking=yes -o ClearAllForwardings=yes $Source "${sshHost}:$remoteTemp/$Name"
    if ($LASTEXITCODE -ne 0) { throw "Upload failed: $Name (exit $LASTEXITCODE)." }
}
function Get-Sha256([string]$Path) {
    $stream = [IO.File]::OpenRead($Path)
    $algorithm = [Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($algorithm.ComputeHash($stream))).Replace('-','').ToLowerInvariant() }
    finally { $stream.Dispose(); $algorithm.Dispose() }
}

try {
    foreach ($tool in @('ssh.exe', 'scp.exe', 'powershell.exe')) { $null = Get-Command $tool -ErrorAction Stop }
    if (!(Test-Path -LiteralPath $remoteScript)) { throw "Missing existing connection script: $remoteScript" }
    $tempDir = Join-Path ([IO.Path]::GetTempPath()) ('paper-sync-' + [guid]::NewGuid().ToString('N'))
    $null = New-Item -ItemType Directory -Path $tempDir
    $files = @(); $dirs = @(); $skippedFigures = 0; $pending = New-Object 'System.Collections.Generic.Stack[string]'
    $pending.Push($paperDir)
    while ($pending.Count -gt 0) {
        foreach ($item in Get-ChildItem -LiteralPath $pending.Pop() -Force) {
            if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Links are not synced: $($item.FullName)" }
            $rel = $item.FullName.Substring($paperDir.Length + 1).Replace('\','/')
            if ($item.PSIsContainer) { $dirs += $rel; $pending.Push($item.FullName); continue }
            if (($rel.Split('/') -contains 'figures') -and ($item.Extension.ToLowerInvariant() -ne '.png')) {
                $skippedFigures++
                continue
            }
            $files += @{ path=$rel; sha256=(Get-Sha256 $item.FullName) }
        }
    }
    Write-Host ("Figures filter: PNG only; skipped {0} non-PNG file(s), kept locally." -f $skippedFigures)
    $manifest = @{ files=@($files); directories=@($dirs); message=('paper: sync ' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz')) }
    $manifestPath = Join-Path $tempDir 'manifest.json'
    [IO.File]::WriteAllText($manifestPath, ($manifest | ConvertTo-Json -Depth 6), $utf8)
    Write-Host 'Checking the server repository and comparing file hashes...'
    $remoteTemp = (Invoke-Remote 'mktemp -d /tmp/paper-sync.XXXXXXXXXX').Trim()
    if ($remoteTemp -notmatch '^/tmp/paper-sync\.[A-Za-z0-9]+$') { throw 'Unexpected remote temporary path.' }
    Send-File $manifestPath 'manifest.json'
    Send-File (Join-Path $paperDir 'sync_paper_server.py') 'helper.py'
    $check = (Invoke-Remote "python3 $remoteTemp/helper.py inspect $remoteTemp/manifest.json") | ConvertFrom-Json
    $changed = @($check.changed)
    Write-Host ("Branch: {0}; upload: {1}/{2} files" -f $check.branch, $changed.Count, $files.Count)
    $archiveArg = '-'
    if ($changed.Count -gt 0) {
        Add-Type -AssemblyName System.IO.Compression
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $archive = Join-Path $tempDir 'changes.zip'
        $zip = [IO.Compression.ZipFile]::Open($archive, [IO.Compression.ZipArchiveMode]::Create)
        try {
            foreach ($rel in $changed) {
                $null = [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, (Join-Path $paperDir $rel), $rel, [IO.Compression.CompressionLevel]::Optimal)
            }
        } finally { $zip.Dispose() }
        Send-File $archive 'changes.zip'
        $archiveArg = "$remoteTemp/changes.zip"
    }
    $result = (Invoke-Remote "python3 $remoteTemp/helper.py sync $remoteTemp/manifest.json $archiveArg") | ConvertFrom-Json
    Write-Host ("SUCCESS: uploaded {0} file(s); {1}; commit {2}" -f $result.uploaded, $result.commit_action, $result.commit)
    Write-Host ("GitHub target: {0}/{1}" -f $result.remote, $result.branch)
    Write-Host 'Submission files stay on local/server only. Remote-only files were retained.'
    exit 0
} catch {
    Write-Host ("ERROR: " + $_.Exception.Message) -ForegroundColor Red
    exit 1
} finally {
    # Remove only this run's generated temporary files, never paper contents.
    if ($remoteTemp -match '^/tmp/paper-sync\.[A-Za-z0-9]+$') {
        try { $null = Invoke-Remote "rm -f -- $remoteTemp/helper.py $remoteTemp/manifest.json $remoteTemp/changes.zip && rmdir -- $remoteTemp" } catch { Write-Warning 'Remote temporary-file cleanup failed.' }
    }
    if ($tempDir -and (Test-Path -LiteralPath $tempDir)) {
        foreach ($name in @('manifest.json','changes.zip')) {
            $p = Join-Path $tempDir $name
            if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force }
        }
        Remove-Item -LiteralPath $tempDir
    }
}
