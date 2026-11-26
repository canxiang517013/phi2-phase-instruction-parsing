#!/usr/bin/env python3
"""P0-4 closed-loop episode driver.

Publishes a fresh heartbeat at 5 Hz, then for each scheduled command publishes
the phase Header and the NL String. Run after the MAPPO node has taken off;
phase_gen must be stopped so this driver owns /cloud/phase.
"""
import argparse
import json
import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import Header, String


class Driver(Node):
    def __init__(self):
        super().__init__('p04_episode_driver')
        self.phase_pub = self.create_publisher(Header, '/cloud/phase', 10)
        self.hb_pub = self.create_publisher(Header, '/cloud/heartbeat', 10)
        self.nl_pub = self.create_publisher(String, '/nl_input', 10)
        self.beat = 0
        self.timer = self.create_timer(0.2, self._heartbeat)

    def _heartbeat(self):
        self.beat += 1
        msg = Header()
        msg.stamp = self.get_clock().now().to_msg()
        msg.frame_id = 'beat_%d' % self.beat
        self.hb_pub.publish(msg)

    def spin_for(self, seconds):
        end = time.time() + seconds
        while time.time() < end:
            rclpy.spin_once(self, timeout_sec=0.05)

    def publish_phase(self, phase):
        msg = Header()
        msg.stamp = self.get_clock().now().to_msg()
        msg.frame_id = phase
        self.phase_pub.publish(msg)

    def publish_nl(self, text):
        msg = String()
        msg.data = text
        self.nl_pub.publish(msg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--episode', type=int, required=True)
    ap.add_argument('--schedules', default='results/p04_sim_A/schedules.json')
    ap.add_argument('--spacing', type=float, default=2.0)
    ap.add_argument('--hold', type=float, default=45.0)
    args = ap.parse_args()

    with open(args.schedules, encoding='utf-8') as fh:
        data = json.load(fh)
    episode = data['episodes'][args.episode]
    cmds = episode['commands']

    rclpy.init()
    node = Driver()
    node.spin_for(1.0)
    log = []
    for i, cmd in enumerate(cmds):
        node.publish_phase(cmd['phase'])
        node.spin_for(0.3)
        node.publish_nl(cmd['user'])
        log.append({'i': i, 'item_id': cmd['item_id'], 'phase': cmd['phase'],
                    'user': cmd['user']})
        print('[driver] %d %s | %s | %s' % (i, cmd['item_id'], cmd['phase'], cmd['user']), flush=True)
        node.spin_for(max(0.2, args.spacing - 0.3))
    node.spin_for(args.hold)
    node.destroy_node()
    rclpy.shutdown()
    print('[driver] done %d commands' % len(log), flush=True)


if __name__ == '__main__':
    main()
