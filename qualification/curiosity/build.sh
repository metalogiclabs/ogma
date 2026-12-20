#!/usr/bin/env bash
set -euo pipefail
root=$PWD
checks=$root/qualification/curiosity
cd demos/curiosity_rover_ogma
test "$(git rev-parse HEAD)" = ef4918f96e1f8722e937305a6cf11c98ebfefe2f
git -C "$root" diff --exit-code 7aed39730c6c44ffac356908040296df916018bd HEAD -- ogma-core ogma-cli
sha256sum manifest/* Dockerfile build.sh
# Resolve the demo's tag once and build with its immutable commit.
grep -Fx 'ARG OGMA_HEAD=v1.17.0' Dockerfile
python3 "$checks/prepare.py" "$root/evidence/Dockerfile"
docker build -f "$root/evidence/Dockerfile" --build-arg OGMA_HEAD=7aed39730c6c44ffac356908040296df916018bd \
    --output type=local,dest=./monitor .
(cd monitor && find . -type f -print0 | sort -z | xargs -0 sha256sum) > "$root/evidence/generated.sha256"
cp -r monitor/copilot/src "$root/evidence/"
python3 "$checks/differential.py" monitor/copilot/src
tar -czf "$root/evidence/monitor.tar.gz" monitor
(
    cd ../curiosity_rover
    base=osrf/space-ros:jazzy-2026.10.0
    digest=sha256:5347771f256a72e15a43bead3ac0fc2fda8fc50fb317b6d3561139bdb309516d
    grep -Fx "FROM $base" Dockerfile
    sed "1cFROM $base@$digest" Dockerfile > "$root/evidence/rover.Dockerfile"
    docker build -f "$root/evidence/rover.Dockerfile" -t osrf/space-ros:curiosity_demo .
)
image=local/curiosity-ogma:qualification
docker build -t "$image" monitor/
docker image inspect --format '{{.Id}} {{.RepoDigests}}' osrf/space-ros:curiosity_demo "$image"
docker run --rm --network none -v "$checks:/checks:ro" --entrypoint /bin/bash "$image" /checks/native.sh
