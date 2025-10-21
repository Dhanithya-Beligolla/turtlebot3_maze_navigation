#!/usr/bin/env python3
"""
Performance Analyzer
Analyzes and compares navigation performance metrics
"""

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Path, Odometry
from geometry_msgs.msg import PoseStamped
import math
import time
import csv
from datetime import datetime


class PerformanceAnalyzer(Node):
    def __init__(self):
        super().__init__('performance_analyzer')
        
        # Subscribers
        self.path_sub = self.create_subscription(
            Path,
            '/plan',
            self.path_callback,
            10
        )
        
        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )
        
        self.goal_sub = self.create_subscription(
            PoseStamped,
            '/goal_pose',
            self.goal_callback,
            10
        )
        
        # Performance metrics
        self.start_time = None
        self.end_time = None
        self.planned_path_length = 0.0
        self.actual_path_length = 0.0
        self.last_pose = None
        self.goal_pose = None
        self.goal_reached = False
        self.obstacle_count = 0
        
        # CSV file for logging
        self.csv_filename = f'performance_log_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        self.init_csv()
        
        self.get_logger().info('Performance Analyzer initialized')
        
    def init_csv(self):
        """Initialize CSV file for logging results"""
        with open(self.csv_filename, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow([
                'Goal ID',
                'Start Time',
                'End Time',
                'Travel Time (s)',
                'Planned Path Length (m)',
                'Actual Path Length (m)',
                'Path Efficiency (%)',
                'Goal Reached'
            ])
    
    def goal_callback(self, msg):
        """Record new goal"""
        self.get_logger().info('New goal received, resetting metrics')
        self.goal_pose = msg
        self.start_time = time.time()
        self.end_time = None
        self.planned_path_length = 0.0
        self.actual_path_length = 0.0
        self.last_pose = None
        self.goal_reached = False
        
    def path_callback(self, msg):
        """Calculate planned path length"""
        if len(msg.poses) < 2:
            return
            
        length = 0.0
        for i in range(len(msg.poses) - 1):
            p1 = msg.poses[i].pose.position
            p2 = msg.poses[i + 1].pose.position
            length += math.sqrt(
                (p2.x - p1.x)**2 + (p2.y - p1.y)**2
            )
        
        self.planned_path_length = length
        self.get_logger().info(f'Planned path length: {length:.2f}m')
        
    def odom_callback(self, msg):
        """Calculate actual traveled distance"""
        current_pose = msg.pose.pose.position
        
        if self.last_pose is not None and self.start_time is not None:
            distance = math.sqrt(
                (current_pose.x - self.last_pose.x)**2 +
                (current_pose.y - self.last_pose.y)**2
            )
            self.actual_path_length += distance
            
            # Check if goal reached
            if self.goal_pose is not None:
                goal_pos = self.goal_pose.pose.position
                dist_to_goal = math.sqrt(
                    (current_pose.x - goal_pos.x)**2 +
                    (current_pose.y - goal_pos.y)**2
                )
                
                if dist_to_goal < 0.2 and not self.goal_reached:
                    self.goal_reached = True
                    self.end_time = time.time()
                    self.log_performance()
        
        self.last_pose = current_pose
        
    def log_performance(self):
        """Log performance metrics to CSV and console"""
        if self.start_time is None:
            return
            
        travel_time = self.end_time - self.start_time if self.end_time else 0
        
        # Calculate efficiency
        efficiency = 0
        if self.actual_path_length > 0:
            efficiency = (self.planned_path_length / self.actual_path_length) * 100
        
        # Log to console
        self.get_logger().info('=== Performance Metrics ===')
        self.get_logger().info(f'Travel Time: {travel_time:.2f}s')
        self.get_logger().info(f'Planned Path: {self.planned_path_length:.2f}m')
        self.get_logger().info(f'Actual Path: {self.actual_path_length:.2f}m')
        self.get_logger().info(f'Path Efficiency: {efficiency:.1f}%')
        self.get_logger().info(f'Goal Reached: {self.goal_reached}')
        
        # Log to CSV
        with open(self.csv_filename, 'a', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                self.start_time,
                self.end_time,
                f'{travel_time:.2f}',
                f'{self.planned_path_length:.2f}',
                f'{self.actual_path_length:.2f}',
                f'{efficiency:.1f}',
                self.goal_reached
            ])
        
        self.get_logger().info(f'Results logged to {self.csv_filename}')


def main(args=None):
    rclpy.init(args=args)
    
    analyzer = PerformanceAnalyzer()
    
    try:
        rclpy.spin(analyzer)
    except KeyboardInterrupt:
        pass
    finally:
        analyzer.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
