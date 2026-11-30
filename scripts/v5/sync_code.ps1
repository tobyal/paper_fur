$base = 'ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur'
scp -q -o BatchMode=yes -o ClearAllForwardings=yes -r src/fur_v5 "${base}/src/"
scp -q -o BatchMode=yes -o ClearAllForwardings=yes -r src/fur_v5_r2 "${base}/src/"
scp -q -o BatchMode=yes -o ClearAllForwardings=yes -r scripts/v5 "${base}/scripts/"
scp -q -o BatchMode=yes -o ClearAllForwardings=yes -r scripts/v5_r2 "${base}/scripts/"
scp -q -o BatchMode=yes -o ClearAllForwardings=yes -r configs/v5 "${base}/configs/"
scp -q -o BatchMode=yes -o ClearAllForwardings=yes -r references/v5 "${base}/references/"
