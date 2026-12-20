#!/usr/bin/env bash
set -eo pipefail
source install/setup.bash
export MONITOR="$(ros2 pkg prefix copilot)/lib/copilot/copilot"
test -x "$MONITOR"
sha256sum "$MONITOR"
for domain in 61 62; do
    ROS_DOMAIN_ID=$domain timeout 100 python3 -u /checks/acceptance.py
done
