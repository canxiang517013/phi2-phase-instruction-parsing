#!/bin/bash
# P0-4 pilot: inject one ASSEMBLE and one RECON command, English, with explicit coordinates.
set -e
source /opt/ros/humble/setup.bash
source ~/px4_ws/install/setup.bash
say() { echo "[$(date +%H:%M:%S)] $1"; }

say "situation ASSEMBLE"
ros2 topic pub -1 /cloud/situation std_msgs/msg/String \
  "data: Assemble formation near (0,0)." > /dev/null
sleep 4

say "NL 1: triangle to (20,10,5)"
ros2 topic pub -1 /nl_input std_msgs/msg/String \
  "data: UAV 1 and UAV 2, form a triangle formation and move to target coordinates (20, 10, 5)." > /dev/null
sleep 10

say "situation RECON"
ros2 topic pub -1 /cloud/situation std_msgs/msg/String \
  "data: Proceed to recon point (30, 20)." > /dev/null
sleep 4

say "NL 2: single to (30,20,5)"
ros2 topic pub -1 /nl_input std_msgs/msg/String \
  "data: UAV 1, move to (30, 20, 5)." > /dev/null
say "pilot commands sent"
