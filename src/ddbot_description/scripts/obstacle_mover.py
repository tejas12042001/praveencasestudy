#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from gazebo_msgs.srv import SetEntityState
import math
import time

class ObstacleMover(Node):
    def __init__(self):
        super().__init__('obstacle_mover')
        self.client = self.create_client(SetEntityState, 'set_entity_state')
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for Gazebo service...')
        
        self.timer = self.create_timer(0.05, self.move_obstacle)
        self.start_time = time.time()
        self.get_logger().info('Moving Obstacle Script Started')

    def move_obstacle(self):
        elapsed = time.time() - self.start_time
        
        # Simple circular path for the obstacle
        req = SetEntityState.Request()
        req.state.name = 'unit_cylinder' # Change to your obstacle name in Gazebo
        req.state.pose.position.x = 2.0 + 1.0 * math.sin(elapsed * 0.5)
        req.state.pose.position.y = 1.0 * math.cos(elapsed * 0.5)
        req.state.pose.position.z = 0.0
        
        self.client.call_async(req)

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleMover()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
