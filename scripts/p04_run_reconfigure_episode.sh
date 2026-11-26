#!/usr/bin/env bash
# Run one RECONFIGURE-only P0-4 episode for the 2026-11-06 contract rerun.
# Usage: scripts/p04_run_reconfigure_episode.sh <tag> <episode_index>
set -e
source /opt/ros/humble/setup.bash
source ~/px4_ws/install/setup.bash
TAG="${1:?tag}"
EP="${2:?episode}"
ROOT="/mnt/d/2026-2027/Phi-2 QLoRA"
cd "$ROOT"
LOG="/tmp/p04R_${TAG}.log"
DEST="$ROOT/results/p04_reconfigure_20261106/logs"
SCHEDULES="$ROOT/results/p04_reconfigure_20261106/schedules.json"
mkdir -p "$DEST"
: > /tmp/mission_commander.jsonl

EPISODE_TICKS="${EPISODE_TICKS:-700}" \
bash launch/launch_4uav_p04_closed.sh > "$LOG" 2>&1 &
LP=$!

for _ in $(seq 1 150); do
  grep -q 'taking off' "$LOG" 2>/dev/null && break
  sleep 1
done
sleep 2
pkill -9 -f 'phase_gen' 2>/dev/null || true
sleep 1

python3 scripts/p04_episode_driver.py \
  --episode "$EP" --schedules "$SCHEDULES" --spacing 1.5 --hold 20 \
  > "/tmp/driver_${TAG}.log" 2>&1 || true

for _ in $(seq 1 180); do
  grep -qE 'episode_end|全部完成' "$LOG" 2>/dev/null && break
  sleep 1
done
sleep 2

cp /tmp/mission_commander.jsonl "$DEST/commander_${TAG}.jsonl" 2>/dev/null || true
cp "/tmp/driver_${TAG}.log" "$DEST/driver_${TAG}.log" 2>/dev/null || true
NEWEST=$(ls -t /tmp/mappo_p04_*.jsonl 2>/dev/null | head -1)
[ -n "$NEWEST" ] && cp "$NEWEST" "$DEST/mappo_${TAG}.jsonl"
cp "$LOG" "$DEST/launch_${TAG}.log" 2>/dev/null || true

pkill -9 -f 'bin/px4' 2>/dev/null || true
pkill -9 -f MicroXRCEAgent 2>/dev/null || true
pkill -9 -f 'mappo_formatio[n]|mission_commande[r]|phase_gen' 2>/dev/null || true
kill "$LP" 2>/dev/null || true
echo "RECONFIGURE_EPISODE_DONE $TAG"
