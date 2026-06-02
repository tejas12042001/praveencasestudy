#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from gazebo_msgs.srv import SetEntityState
import math
import time

class ObstacleMover(Node):
    def __init__(self):
        super().__init__('obstacle_mover')
        # Using the absolute path to match the plugin in ddbot.world
        self.client = self.create_client(SetEntityState, '/set_entity_state')
        
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for Gazebo /set_entity_state service...')
        
        # 20Hz update rate (0.05s) provides smooth motion for the LiDAR to track
        self.timer = self.create_timer(0.05, self.move_obstacle)
        self.start_time = time.time()
        self.get_logger().info('Obstacle Mover Node Active - Target: unit_cylinder')

    def move_obstacle(self):
        elapsed = time.time() - self.start_time
        
        req = SetEntityState.Request()
        req.state.name = 'unit_cylinder' 
        
        # Circular path with 1.0m radius, centered at X=2.0
        # This keeps the cylinder in front of the robot's starting position
        req.state.pose.position.x = 2.0 + 1.0 * math.sin(elapsed * 0.5)
        req.state.pose.position.y = 1.0 * math.cos(elapsed * 0.5)
        req.state.pose.position.z = 0.0
        
        # We don't need to wait for the result, just send and continue
        self.client.call_async(req)

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleMover()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
