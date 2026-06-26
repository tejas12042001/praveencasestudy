#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from visualization_msgs.msg import Marker
import math

class TargetFollowerPro(Node):
    def __init__(self):
        super().__init__('target_follower_pro')
        
        # ROS 2 Communication Setup
        self.subscription = self.create_subscription(LaserScan, '/scan', self.listener_callback, 10)
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.marker_pub = self.create_publisher(Marker, '/target_marker', 10)
        
        # Configuration Parameters (Tweak these for your specific robot)
        self.min_dist = 0.55       # Ignore ground-hit and chassis (set higher if tilting)
        self.target_dist = 0.70    # Desired distance to maintain from target
        self.max_speed = 0.12       # Meters per second
        self.safety_limit = 0.35   # Emergency stop distance
        
        self.get_logger().info('DIT Master Project: Pro-Level Follower Started')

    def create_marker(self, x, y):
        """Creates a Green Sphere marker for RViz at the calculated target centroid."""
        marker = Marker()
        marker.header.frame_id = "base_link-v5"
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.type = Marker.SPHERE
        marker.action = Marker.ADD
        marker.pose.position.x = x
        marker.pose.position.y = y
        marker.pose.position.z = 0.15
        marker.scale.x, marker.scale.y, marker.scale.z = 0.2, 0.2, 0.2
        marker.color.a, marker.color.g = 1.0, 1.0 # Opaque Green
        return marker

    def listener_callback(self, msg):
        targets_x, targets_y = [], []
        emergency_stop = False
        
        for i, distance in enumerate(msg.ranges):
            angle = msg.angle_min + (i * msg.angle_increment)
            
            # 1. EMERGENCY SAFETY LAYER
            # If any object is in the immediate front path (60 deg cone)
            if distance < self.safety_limit and abs(angle) < 0.52:
                emergency_stop = True

            # 2. TARGET PERCEPTION LAYER
            # Filter points to find the intended moving obstacle
            if self.min_dist < distance < 2.5 and abs(angle) < 0.78: 
                targets_x.append(distance * math.cos(angle))
                targets_y.append(distance * math.sin(angle))

        drive_msg = Twist()

        if emergency_stop:
            self.get_logger().warn('SAFETY STOP: Object too close!')
            drive_msg.linear.x = 0.0
            drive_msg.angular.z = 0.0
        elif targets_x:
            # Centroid Averaging (Stable tracking)
            avg_x = sum(targets_x) / len(targets_x)
            avg_y = sum(targets_y) / len(targets_y)
            
            # Update RViz Visualization
            self.marker_pub.publish(self.create_marker(avg_x, avg_y))
            
            # P-Controller Logic
            # Linear: Error = (Actual X - Desired X)
            lin_error = avg_x - self.target_dist
            raw_vel = lin_error * 0.1
            drive_msg.linear.x = min(self.max_speed, max(-0.05, lin_error * raw_vel))
            
            # Angular: Keep Target centered (Y=0)
            drive_msg.angular.z = avg_y * 0.5 
            
            self.get_logger().info(f'Tracking Target -> X:{avg_x:.2f} Y:{avg_y:.2f}')
        else:
            # Idle state
            drive_msg.linear.x = 0.0
            drive_msg.angular.z = 0.0
        
        self.publisher.publish(drive_msg)

def main(args=None):
    rclpy.init(args=args)
    node = TargetFollowerPro()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
