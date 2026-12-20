"""Headless test of the unmodified Space ROS Curiosity Ogma executable."""
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import time

ODOM = '/model/curiosity_mars_rover/odometry'
ALARM = '/copilot/handlerKeepRoverInCheck'
# Literal expectations, independent of the generated code and manifest.
OUT = math.nextafter(2.5, math.inf)
IN = math.nextafter(2.5, 0.0)
CASES = (
    (0., 0., False), (3., 0., True), (2.5, 0., False),
    (-3., 0., True), (-2.5, 0., False), (0., 3., False),
    (2., 2., False), (OUT, 0., True), (IN, 0., False),
    (-OUT, 0., True), (-IN, 0., False), (3., 3., True),
    (3., 3., True), (0., 0., False), (-3., 0., True),
)


def run():
    import rclpy
    from nav_msgs.msg import Odometry
    from std_msgs.msg import Empty

    rclpy.init()
    node = rclpy.create_node('curiosity_acceptance')
    pub = node.create_publisher(Odometry, ODOM, 10)
    events = []
    sub = node.create_subscription(Empty, ALARM, lambda msg: events.append(time.monotonic()), 10)
    binary = Path(os.environ['MONITOR'])
    proc = subprocess.Popen([str(binary)])

    def matched():
        return pub.get_subscription_count() == 1 and sub.get_publisher_count() == 1

    def spin_until(condition, seconds):
        deadline = time.monotonic() + seconds
        while not condition():
            if proc.poll() is not None:
                raise RuntimeError(f'monitor exited with {proc.returncode}')
            left = deadline - time.monotonic()
            if left <= 0:
                return False
            rclpy.spin_once(node, timeout_sec=min(left, 0.025))
        return True

    def sample(index, x, y, expected):
        if not matched() or proc.poll() is not None:
            raise RuntimeError('lost graph match or monitor')
        before = len(events)
        msg = Odometry()
        msg.header.frame_id = 'odom'
        msg.header.stamp = node.get_clock().now().to_msg()
        msg.pose.pose.orientation.w = 1.
        msg.pose.pose.position.x, msg.pose.pose.position.y = x, y
        pub.publish(msg)
        if expected:
            spin_until(lambda: len(events) > before, 3.)
        # Empty messages carry no sequence ID. Allow a bounded quiet window
        # after each publication and also require the exact cumulative count.
        spin_until(lambda: False, 0.35)
        observed = len(events) - before
        print(json.dumps(dict(case=index, x=x, y=y, alarms=observed,
                              expected=int(expected))), flush=True)
        if observed != int(expected) or not matched() or proc.poll() is not None:
            raise RuntimeError(f'case {index} failed')

    try:
        if not spin_until(matched, 30.):
            raise RuntimeError('missing or ambiguous ROS endpoints')
        spin_until(lambda: False, 0.5)
        if events:
            raise RuntimeError('unprompted alarm at startup')
        sample(-1, 3., 0., True)
        for i, case in enumerate(CASES):
            sample(i, *case)
        if len(events) != 1 + sum(row[2] for row in CASES):
            raise RuntimeError('alarm total mismatch')
    finally:
        if proc.poll() is None:
            proc.send_signal(signal.SIGINT)
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            raise
        finally:
            node.destroy_node()
            rclpy.shutdown()
    if proc.returncode:
        raise RuntimeError(f'monitor shutdown status {proc.returncode}')


if __name__ == '__main__':
    run()
