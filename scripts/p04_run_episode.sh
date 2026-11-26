#!/bin/bash
# Run one P0-4 episode: start stack, inject the fixed pilot command timeline, wait for
# episode_end, archive logs, then stop PX4/ROS. Usage: p04_run_episode.sh <tag>
set -e
TAG="${1:-ep}"
ROOT="/mnt/d/2026-2027/Phi-2 QLoRA"
cd "$ROOT"
LOG="/tmp/p04_${TAG}.log"
: > /tmp/mission_commander.jsonl

bash launch/launch_4uav_p04_closed.sh > "$LOG" 2>&1 &
LP=$!

for _ in $(seq 1 150); do
  grep -q 'taking off' "$LOG" 2>/dev/null && break
  sleep 1
done
sleep 2
bash scripts/p04_pilot_en.sh > "/tmp/pilot_${TAG}.log" 2>&1 || true

for _ in $(seq 1 300); do
  grep -qE 'episode_end|全部完成' "$LOG" 2>/dev/null && break
  sleep 1
done
sleep 3

cp /tmp/mission_commander.jsonl "/tmp/commander_${TAG}.jsonl" 2>/dev/null || true
NEWEST=$(ls -t /tmp/mappo_p04_*.jsonl 2>/dev/null | head -1)
[ -n "$NEWEST" ] && cp "$NEWEST" "/tmp/mappo_${TAG}.jsonl"

pkill -9 -f 'bin/px4' 2>/dev/null || true
pkill -9 -f MicroXRCEAgent 2>/dev/null || true
pkill -9 -f 'mappo_formatio[n]|mission_commande[r]|phase_ge[n] ' 2>/dev/null || true
kill "$LP" 2>/dev/null || true
echo "EPISODE_DONE $TAG"
