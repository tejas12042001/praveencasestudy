#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import math

class ObstacleTracker(Node):
    def __init__(self):
        super().__init__('obstacle_tracker')
        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.listener_callback, # This name must match the def below
            10)
        self.get_logger().info('Stable Centroid Tracker Started!')

    def listener_callback(self, msg):
        targets_x = []
        targets_y = []
        
        for i, distance in enumerate(msg.ranges):
            # Filter 1: Ignore the robot's own body (back of chassis is at ~0.38m)
            # Filter 2: Ignore noise beyond 3.0m
            if 0.45 < distance < 3.0: 
                angle = msg.angle_min + (i * msg.angle_increment)
                
                # Convert to Cartesian
                x = distance * math.cos(angle)
                y = distance * math.sin(angle)
                
                targets_x.append(x)
                targets_y.append(y)

        if targets_x:
            # Calculate the Mean (Centroid) to stop the Y-axis flickering
            avg_x = sum(targets_x) / len(targets_x)
            avg_y = sum(targets_y) / len(targets_y)

            self.get_logger().info(f'Target Center -> X: {avg_x:.2f}m, Y: {avg_y:.2f}m | Points: {len(targets_x)}')
        else:
            self.get_logger().info('Searching for targets...')

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleTracker()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
