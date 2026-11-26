#!/bin/bash
# Run one P0-4 experiment-A episode with 6 scheduled commands.
# Usage: p04_run_episode_A.sh <tag> <episode_index>
set -e
source /opt/ros/humble/setup.bash
source ~/px4_ws/install/setup.bash
TAG="${1:?tag}"
EP="${2:?episode}"
ROOT="/mnt/d/2026-2027/Phi-2 QLoRA"
cd "$ROOT"
LOG="/tmp/p04A_${TAG}.log"
DEST="$ROOT/results/p04_sim_A/logs"
mkdir -p "$DEST"
: > /tmp/mission_commander.jsonl

bash launch/launch_4uav_p04_closed.sh > "$LOG" 2>&1 &
LP=$!

for _ in $(seq 1 150); do
  grep -q 'taking off' "$LOG" 2>/dev/null && break
  sleep 1
done
sleep 2
# Take ownership of /cloud/phase; phase_gen would otherwise race the driver.
pkill -9 -f 'phase_gen' 2>/dev/null || true
sleep 1

python3 scripts/p04_episode_driver.py --episode "$EP" --spacing 1.5 \
  > "/tmp/driver_${TAG}.log" 2>&1 || true

for _ in $(seq 1 300); do
  grep -qE 'episode_end|全部完成' "$LOG" 2>/dev/null && break
  sleep 1
done
sleep 2

cp /tmp/mission_commander.jsonl "$DEST/commander_${TAG}.jsonl" 2>/dev/null || true
cp "/tmp/driver_${TAG}.log" "$DEST/driver_${TAG}.log" 2>/dev/null || true
NEWEST=$(ls -t /tmp/mappo_p04_*.jsonl 2>/dev/null | head -1)
[ -n "$NEWEST" ] && cp "$NEWEST" "$DEST/mappo_${TAG}.jsonl"

pkill -9 -f 'bin/px4' 2>/dev/null || true
pkill -9 -f MicroXRCEAgent 2>/dev/null || true
pkill -9 -f 'mappo_formatio[n]|mission_commande[r]|phase_gen' 2>/dev/null || true
kill "$LP" 2>/dev/null || true
echo "EPISODE_DONE $TAG"
