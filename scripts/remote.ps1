param([Parameter(Mandatory=$true)][string]$Command)
$remoteCommand = 'cd /mnt/sda/ubuntu/lkx/papers/paper_fur && export http_proxy=http://127.0.0.1:17891 https_proxy=http://127.0.0.1:17891 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg && ' + $Command
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ClearAllForwardings=yes ubuntuA6000 $remoteCommand
exit $LASTEXITCODE
