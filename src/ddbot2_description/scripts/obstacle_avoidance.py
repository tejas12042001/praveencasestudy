#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
import numpy as np

class ObstacleAvoidanceNode(Node):
    def __init__(self):
        super().__init__('obstacle_avoidance_node')
        
        # Subscribers and Publishers
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # Safety thresholds
        self.safe_distance = 0.6  # Distance in meters to trigger avoidance
        self.linear_speed = 0.2   # Cruising speed
        self.angular_speed = 0.5  # Turning/evading speed
        
        self.get_logger().info('Reactive Obstacle Avoidance Node Initialized.')

    def scan_callback(self, msg):
        twist = Twist()
        
        # Convert laser ranges array to a numpy array for fast manipulation
        ranges = np.array(msg.ranges)
        
        # Filter out invalid readings (inf, nan, or zero self-reflections)
        ranges = np.where((ranges < msg.range_min) | (ranges > msg.range_max), np.inf, ranges)
        
        # Divide the 360-degree LiDAR sweep into 3 critical sectors: Left, Front, Right
        num_readings = len(ranges)
        sector_size = num_readings // 3
        
        # Assuming index 0 is directly behind, or adapting to typical middle-index front distributions:
        # Let's dynamically calculate based on angles
        right_sector = ranges[0 : sector_size]
        front_sector = ranges[sector_size : 2 * sector_size]
        left_sector = ranges[2 * sector_size : num_readings]
        
        # Find minimum distances in each zone
        min_right = np.min(right_sector) if len(right_sector) > 0 else np.inf
        min_front = np.min(front_sector) if len(front_sector) > 0 else np.inf
        min_left = np.min(left_sector) if len(left_sector) > 0 else np.inf
        
        # REACTION LOGIC (State Machine)
        if min_front < self.safe_distance:
            # Something is directly in front! Back up and turn away from the closest wall
            self.get_logger().warn(f'OBSTACLE DETECTED DETECTED FRONT! Distance: {min_front:.2f}m')
            twist.linear.x = -0.1  # Gentle reverse to break deadlock
            if min_left < min_right:
                twist.angular.z = -self.angular_speed  # Turn right
            else:
                twist.angular.z = self.angular_speed   # Turn left
        
        elif min_left < self.safe_distance:
            # Obstacle creeping up on the left side
            self.get_logger().info('Avoiding Left Obstacle...')
            twist.linear.x = self.linear_speed * 0.5  # Slow down forward progress
            twist.angular.z = -self.angular_speed     # Sharp right turn
            
        elif min_right < self.safe_distance:
            # Obstacle creeping up on the right side
            self.get_logger().info('Avoiding Right Obstacle...')
            twist.linear.x = self.linear_speed * 0.5  # Slow down forward progress
            twist.angular.z = self.angular_speed      # Sharp left turn
            
        else:
            # Path is completely clear, maintain cruise speed
            twist.linear.x = self.linear_speed
            twist.angular.z = 0.0

        # Publish the computed velocities to the 4WD base
        self.cmd_vel_pub.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoidanceNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        # Safely park the robot on shutdown
        stop_twist = Twist()
        node.cmd_vel_pub.publish(stop_twist)
        node.get_logger().info('Shutting down avoidance loop. Robot stopped safely.')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
