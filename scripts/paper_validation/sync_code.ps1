$ErrorActionPreference = 'Stop'
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$remoteRoot = '/mnt/sda/ubuntu/lkx/papers/paper_fur'
$wrapper = Join-Path $root 'scripts/remote.ps1'
$inventoryCode = 'import json,hashlib,pathlib; root=pathlib.Path("."); print(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for d in ["src/fur_paper","scripts/paper_validation","configs/paper_validation","references/paper_validation"] for p in (root/d).glob("*") if p.is_file()}))'
$encoded = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($inventoryCode))
$command = '.venv_v2/bin/python -c '+[char]34+'import base64;exec(base64.b64decode('+[char]39+$encoded+[char]39+'))'+[char]34
$inventoryText = & pwsh -NoProfile -File $wrapper -Command $command
if ($LASTEXITCODE -ne 0) { throw 'Remote inventory failed' }
$inventory = ($inventoryText -join "`n") | ConvertFrom-Json -AsHashtable
$changed = [Collections.Generic.List[string]]::new()
foreach ($part in @('src/fur_paper','scripts/paper_validation','configs/paper_validation','references/paper_validation')) {
    $files = Get-ChildItem -LiteralPath (Join-Path $root $part) -File
    foreach ($file in $files) {
        $relative = $part+'/'+$file.Name
        $hash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($inventory[$relative] -eq $hash) { continue }
        & scp -q -o BatchMode=yes -o ClearAllForwardings=yes $file.FullName ('ubuntuA6000:'+$remoteRoot+'/'+$relative+'.upload')
        if ($LASTEXITCODE -ne 0) { throw "Failed to stage $relative" }
        $changed.Add($relative)
    }
}
if ($changed.Count -gt 0) {
    $manifest = ConvertTo-Json -InputObject @($changed.ToArray()) -Compress
    $manifest64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($manifest))
    $publishCode = 'import os,json,base64,pathlib; root=pathlib.Path("'+$remoteRoot+'").resolve(); names=json.loads(base64.b64decode("'+$manifest64+'")); assert all((root/n).resolve().is_relative_to(root) for n in names); [(os.replace(str(root/n)+".upload",root/n)) for n in names]; print("Atomically synchronized",len(names),"changed files")'
    $encoded = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($publishCode))
    $command = '.venv_v2/bin/python -c '+[char]34+'import base64;exec(base64.b64decode('+[char]39+$encoded+[char]39+'))'+[char]34
    & pwsh -NoProfile -File $wrapper -Command $command
    if ($LASTEXITCODE -ne 0) { throw 'Atomic publish failed' }
}
