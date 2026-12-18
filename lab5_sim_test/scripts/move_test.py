#!/usr/bin/env python3
import math
import sys
import time

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.parameter import Parameter

class MoveTest(Node):
    def __init__(self):

        super().__init__('move_test',
                         parameter_overrides=[Parameter('use_sim_time', value=True)])
        self.speed = self.declare_parameter('speed', 0.2).value
        self.duration = self.declare_parameter('duration', 3.0).value
        self.tolerance = self.declare_parameter('tolerance', 0.05).value

        self.odom = None
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)
        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)

    def on_odom(self, msg):
        self.odom = msg

    def sim_now(self):
        return self.get_clock().now().nanoseconds / 1e9

    def spin_for(self, sim_seconds, publish=None):
        start = self.sim_now()
        while rclpy.ok() and self.sim_now() - start < sim_seconds:
            if publish is not None:
                self.cmd_pub.publish(publish)
            rclpy.spin_once(self, timeout_sec=0.05)

    def wait_ready(self, timeout=60.0):
        deadline = time.monotonic() + timeout
        while rclpy.ok() and time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.1)
            if (self.odom is not None and self.sim_now() > 0.0
                    and self.cmd_pub.get_subscription_count() > 0):
                return True
        return False

def pose_str(odom):
    p = odom.pose.pose.position
    q = odom.pose.pose.orientation
    yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
    return f'x={p.x:+.4f} м, y={p.y:+.4f} м, yaw={math.degrees(yaw):+.2f}°'

def main():
    rclpy.init()
    node = MoveTest()
    log = node.get_logger()
    wall_start = time.monotonic()

    try:
        log.info('Чекаю на /odom, /clock та міст /cmd_vel ...')
        assert node.wait_ready(), 'не отримано /odom або /clock - симуляція не запущена?'

        node.spin_for(1.0, publish=Twist())
        x_init = node.odom.pose.pose.position.x
        log.info(f'Початкова позиція: {pose_str(node.odom)}')

        cmd = Twist()
        cmd.linear.x = node.speed
        t0 = node.sim_now()
        log.info(f'Публікую /cmd_vel: linear.x = {node.speed} м/с протягом {node.duration} с ...')
        node.spin_for(node.duration, publish=cmd)
        log.info(f'Рух тривав {node.sim_now() - t0:.2f} с часу симуляції')

        node.spin_for(1.0, publish=Twist())
        x_new = node.odom.pose.pose.position.x
        expected = x_init + node.speed * node.duration
        error = x_new - expected
        log.info(f'Нова позиція:       {pose_str(node.odom)}')
        log.info(f'Пройдено: {x_new - x_init:.4f} м, очікувалось {node.speed * node.duration:.3f} м, '
                 f'похибка {error:+.4f} м (допуск ±{node.tolerance} м)')

        assert abs(error) <= node.tolerance, \
            f'x_new={x_new:.4f} не в межах {expected:.4f} ± {node.tolerance}'

        log.info(f'ТЕСТ ПРОЙДЕНО за {time.monotonic() - wall_start:.1f} с реального часу')
        result = 0
    except AssertionError as e:
        log.error(f'ТЕСТ ПРОВАЛЕНО: {e}')
        result = 1
    finally:
        node.cmd_pub.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()
    sys.exit(result)

if __name__ == '__main__':
    main()
