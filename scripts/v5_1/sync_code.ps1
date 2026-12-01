$ErrorActionPreference = 'Stop'
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
foreach ($part in @('src/fur_v5_1','scripts/v5_1','configs/v5_1','references/v5_1')) {
    $files = Get-ChildItem -LiteralPath (Join-Path $root $part) -File
    if ($files.Count -gt 0) {
        & scp -q -o BatchMode=yes -o ClearAllForwardings=yes @($files.FullName) ('ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur/' + $part + '/')
        if ($LASTEXITCODE -ne 0) { throw "Failed to synchronize $part" }
    }
}
