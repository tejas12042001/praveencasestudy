#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from visualization_msgs.msg import Marker
import numpy as np

class ObstacleAvoidanceFollower(Node):
    def __init__(self):
        super().__init__('obstacle_avoidance_follower')
        
        # Communication Infrastructure
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.marker_pub = self.create_publisher(Marker, '/visualization_marker', 10)
        
        # Expanded Safety Buffers to counteract teleporting entities
        self.critical_stop = 0.85   # Triggers early while the cylinder swings in
        self.slow_avoidance = 1.30  # Begins proactive nudging wide out of the circular track
        self.target_distance = 1.5 
        
        self.linear_speed = 0.15
        self.max_angular_speed = 0.70  # Higher torque steering authority
        self.current_angular_z = 0.0  
        
        self.get_logger().info('Orbit-Aware Evasion Tracking Node Active.')

    def scan_callback(self, msg):
        twist = Twist()
        ranges = np.array(msg.ranges)
        
        ranges = np.where((ranges < msg.range_min) | (ranges > msg.range_max), np.inf, ranges)
        
        num_readings = len(ranges)  
        mid_idx = num_readings // 2
        span = num_readings // 6  
        
        front_sector = ranges[mid_idx - span : mid_idx + span]
        left_sector = ranges[mid_idx + span : mid_idx + (2 * span)]
        right_sector = ranges[mid_idx - (2 * span) : mid_idx - span]
        
        min_front = np.min(front_sector) if len(front_sector) > 0 else np.inf
        min_left = np.min(left_sector) if len(left_sector) > 0 else np.inf
        min_right = np.min(right_sector) if len(right_sector) > 0 else np.inf
        
        target_angular_z = 0.0

        # SPATIAL ESCAPE STATE TREE
        if min_front < self.critical_stop:
            # Escape Orbit: Rapid diagonal reverse arc to slide completely behind the path trajectory
            twist.linear.x = -0.18  
            # Force an assertive, continuous blind-spot turn away from the moving threat
            if min_left < min_right:
                target_angular_z = -self.max_angular_speed
            else:
                target_angular_z = self.max_angular_speed
            self.get_logger().warn(f'ORBIT ESCAPE! Path compromised at {min_front:.2f}m. Clearing orbital ring.')
            
        elif min_left < self.slow_avoidance:
            # Anticipate cylinder sweep: Slide linear trajectory backward and steer right
            twist.linear.x = -0.05
            target_angular_z = -self.max_angular_speed * 0.8
            self.get_logger().info('Proactive Shift: Moving Right away from sweeping target.')
            
        elif min_right < self.slow_avoidance:
            # Anticipate cylinder sweep: Slide linear trajectory backward and steer left
            twist.linear.x = -0.05
            target_angular_z = self.max_angular_speed * 0.8
            self.get_logger().info('Proactive Shift: Moving Left away from sweeping target.')
            
        else:
            # Clear space: Safely resume focus tracking
            if min_front != np.inf and min_front < 3.2:
                error_dist = min_front - self.target_distance
                twist.linear.x = float(np.clip(0.4 * error_dist, -self.linear_speed, self.linear_speed))
            else:
                twist.linear.x = self.linear_speed
                target_angular_z = 0.0

        # Smoothing array interpolation
        self.current_angular_z = 0.5 * self.current_angular_z + 0.5 * target_angular_z
        twist.angular.z = self.current_angular_z

        self.cmd_vel_pub.publish(twist)
        self.publish_target_marker(min_front)

    def publish_target_marker(self, target_dist):
        marker = Marker()
        marker.header.frame_id = "base_link-v5"
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = "tracking_target"
        marker.id = 0
        marker.type = Marker.SPHERE
        marker.action = Marker.ADD
        
        if target_dist != np.inf:
            marker.pose.position.x = float(target_dist)
        else:
            marker.pose.position.x = 1.5
            
        marker.pose.position.y = 0.0
        marker.pose.position.z = 0.25  
        
        marker.scale.x = 0.18
        marker.scale.y = 0.18
        marker.scale.z = 0.18
        
        marker.color.a = 1.0  
        marker.color.r = 0.0
        marker.color.g = 1.0  
        marker.color.b = 0.0
        
        self.marker_pub.publish(marker)

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoidanceFollower()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        stop = Twist()
        node.cmd_vel_pub.publish(stop)
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
