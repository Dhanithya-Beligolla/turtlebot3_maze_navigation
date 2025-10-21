#!/usr/bin/env python3
"""
Goal Selector Node
Allows user to click on map in RViz and sends goal to Nav2
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
import time


class GoalSelector(Node):
    def __init__(self):
        super().__init__('goal_selector')
        
        # Action client for Nav2
        self._action_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        
        # Subscriber to goal pose from RViz
        self.subscription = self.create_subscription(
            PoseStamped,
            '/goal_pose',
            self.goal_callback,
            10
        )
        
        self.get_logger().info('Goal Selector Node initialized')
        self.start_time = None
        
    def goal_callback(self, msg):
        """Callback when a goal is received from RViz"""
        self.get_logger().info(f'Received goal: x={msg.pose.position.x:.2f}, y={msg.pose.position.y:.2f}')
        
        # Record start time
        self.start_time = time.time()
        
        # Wait for action server
        self._action_client.wait_for_server()
        
        # Create goal message
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose = msg
        
        # Send goal
        self.get_logger().info('Sending goal to Nav2...')
        send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )
        send_goal_future.add_done_callback(self.goal_response_callback)
        
    def goal_response_callback(self, future):
        """Callback when goal is accepted/rejected"""
        goal_handle = future.result()
        
        if not goal_handle.accepted:
            self.get_logger().error('Goal rejected by Nav2')
            return
            
        self.get_logger().info('Goal accepted by Nav2')
        
        # Get result
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.get_result_callback)
        
    def feedback_callback(self, feedback_msg):
        """Callback for navigation feedback"""
        feedback = feedback_msg.feedback
        current_pose = feedback.current_pose.pose
        
        self.get_logger().info(
            f'Current position: x={current_pose.position.x:.2f}, '
            f'y={current_pose.position.y:.2f}',
            throttle_duration_sec=2.0
        )
        
    def get_result_callback(self, future):
        """Callback when navigation is complete"""
        result = future.result().result
        
        if self.start_time:
            elapsed_time = time.time() - self.start_time
            self.get_logger().info(f'Navigation completed in {elapsed_time:.2f} seconds')
            self.start_time = None
        else:
            self.get_logger().info('Navigation completed')


def main(args=None):
    rclpy.init(args=args)
    
    goal_selector = GoalSelector()
    
    try:
        rclpy.spin(goal_selector)
    except KeyboardInterrupt:
        pass
    finally:
        goal_selector.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
