#!/usr/bin/env bash
set -eo pipefail
source install/setup.bash
export MONITOR="$(ros2 pkg prefix copilot)/lib/copilot/copilot"
test -x "$MONITOR"
sha256sum "$MONITOR"
# The isolated container has only loopback. Use explicit unicast discovery.
export CYCLONEDDS_URI='<CycloneDDS><Domain><General><Interfaces><NetworkInterface name="lo"/></Interfaces><AllowMulticast>false</AllowMulticast></General><Discovery><ParticipantIndex>auto</ParticipantIndex><Peers><Peer address="127.0.0.1"/></Peers></Discovery></Domain></CycloneDDS>'
for domain in 61 62; do
    echo "ROS_DOMAIN_ID=$domain"
    ROS_DOMAIN_ID=$domain timeout 100 python3 -u /checks/acceptance.py
done
