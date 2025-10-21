"""
Deep Q-Learning Navigation for TurtleBot3
Implements DQN for autonomous maze navigation
"""

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import random
from collections import deque
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import math


class DQNNetwork(nn.Module):
    """Deep Q-Network architecture"""
    
    def __init__(self, state_size, action_size):
        super(DQNNetwork, self).__init__()
        
        self.fc1 = nn.Linear(state_size, 128)
        self.fc2 = nn.Linear(128, 128)
        self.fc3 = nn.Linear(128, 64)
        self.fc4 = nn.Linear(64, action_size)
        
        self.relu = nn.ReLU()
        
    def forward(self, x):
        x = self.relu(self.fc1(x))
        x = self.relu(self.fc2(x))
        x = self.relu(self.fc3(x))
        x = self.fc4(x)
        return x


class ReplayBuffer:
    """Experience replay buffer for DQN"""
    
    def __init__(self, capacity=10000):
        self.buffer = deque(maxlen=capacity)
    
    def push(self, state, action, reward, next_state, done):
        self.buffer.append((state, action, reward, next_state, done))
    
    def sample(self, batch_size):
        batch = random.sample(self.buffer, batch_size)
        states, actions, rewards, next_states, dones = zip(*batch)
        return (
            torch.FloatTensor(states),
            torch.LongTensor(actions),
            torch.FloatTensor(rewards),
            torch.FloatTensor(next_states),
            torch.FloatTensor(dones)
        )
    
    def __len__(self):
        return len(self.buffer)


class DQNAgent(Node):
    """DQN Agent for TurtleBot3 navigation"""
    
    # Action space
    ACTIONS = {
        0: (0.15, 0.0),      # Forward
        1: (0.0, 0.5),       # Rotate left
        2: (0.0, -0.5),      # Rotate right
        3: (0.1, 0.3),       # Forward + left
        4: (0.1, -0.3),      # Forward + right
        5: (0.0, 0.0),       # Stop
    }
    
    def __init__(self):
        super().__init__('dqn_agent')
        
        # State and action dimensions
        self.state_size = 24  # 24 LiDAR readings
        self.action_size = len(self.ACTIONS)
        
        # Hyperparameters
        self.gamma = 0.99           # Discount factor
        self.epsilon = 1.0          # Exploration rate
        self.epsilon_min = 0.01
        self.epsilon_decay = 0.995
        self.learning_rate = 0.001
        self.batch_size = 64
        self.target_update = 10
        
        # Networks
        self.policy_net = DQNNetwork(self.state_size, self.action_size)
        self.target_net = DQNNetwork(self.state_size, self.action_size)
        self.target_net.load_state_dict(self.policy_net.state_dict())
        self.target_net.eval()
        
        # Optimizer and loss
        self.optimizer = optim.Adam(self.policy_net.parameters(), lr=self.learning_rate)
        self.criterion = nn.MSELoss()
        
        # Replay buffer
        self.memory = ReplayBuffer()
        
        # ROS publishers and subscribers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10
        )
        self.odom_sub = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10
        )
        
        # State variables
        self.current_scan = None
        self.current_pose = None
        self.goal_pose = (3.0, 3.0)  # Example goal
        self.last_distance_to_goal = None
        self.collision = False
        self.episode_step = 0
        self.episode = 0
        
        # Training control
        self.timer = self.create_timer(0.1, self.step)  # 10 Hz
        
        self.get_logger().info('DQN Agent initialized')
        
    def scan_callback(self, msg):
        """Process LiDAR scan data"""
        # Sample 24 equally spaced readings from 360 degree scan
        ranges = np.array(msg.ranges)
        ranges = np.nan_to_num(ranges, nan=3.5, posinf=3.5)
        
        # Sample every 15 degrees (360/24 = 15)
        step = len(ranges) // self.state_size
        self.current_scan = ranges[::step][:self.state_size]
        
        # Check for collision
        if np.min(self.current_scan) < 0.15:
            self.collision = True
    
    def odom_callback(self, msg):
        """Process odometry data"""
        self.current_pose = (
            msg.pose.pose.position.x,
            msg.pose.pose.position.y
        )
    
    def get_state(self):
        """Get current state from sensors"""
        if self.current_scan is None:
            return None
        
        # State: LiDAR readings normalized
        state = self.current_scan / 3.5  # Normalize by max range
        return state
    
    def calculate_reward(self):
        """Calculate reward for current state"""
        if self.collision:
            return -100  # Large penalty for collision
        
        if self.current_pose is None:
            return 0
        
        # Calculate distance to goal
        distance = math.sqrt(
            (self.goal_pose[0] - self.current_pose[0])**2 +
            (self.goal_pose[1] - self.current_pose[1])**2
        )
        
        # Reward based on distance change
        reward = 0
        if self.last_distance_to_goal is not None:
            reward = (self.last_distance_to_goal - distance) * 100
        
        self.last_distance_to_goal = distance
        
        # Bonus for reaching goal
        if distance < 0.3:
            reward += 200
            return reward, True  # Goal reached
        
        # Small penalty for time
        reward -= 1
        
        return reward, False
    
    def select_action(self, state):
        """Select action using epsilon-greedy policy"""
        if random.random() < self.epsilon:
            return random.randrange(self.action_size)
        
        with torch.no_grad():
            state_tensor = torch.FloatTensor(state).unsqueeze(0)
            q_values = self.policy_net(state_tensor)
            return q_values.argmax().item()
    
    def train(self):
        """Train the network using experience replay"""
        if len(self.memory) < self.batch_size:
            return
        
        # Sample batch
        states, actions, rewards, next_states, dones = self.memory.sample(self.batch_size)
        
        # Compute Q values
        q_values = self.policy_net(states).gather(1, actions.unsqueeze(1))
        
        # Compute target Q values
        with torch.no_grad():
            next_q_values = self.target_net(next_states).max(1)[0]
            target_q_values = rewards + (1 - dones) * self.gamma * next_q_values
        
        # Compute loss
        loss = self.criterion(q_values.squeeze(), target_q_values)
        
        # Optimize
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()
        
        return loss.item()
    
    def step(self):
        """Execute one step of the agent"""
        state = self.get_state()
        
        if state is None:
            return
        
        # Select and execute action
        action = self.select_action(state)
        linear_vel, angular_vel = self.ACTIONS[action]
        
        cmd = Twist()
        cmd.linear.x = linear_vel
        cmd.angular.z = angular_vel
        self.cmd_vel_pub.publish(cmd)
        
        # Get reward
        reward, done = self.calculate_reward()
        
        # Get next state
        next_state = self.get_state()
        
        # Store transition
        if next_state is not None:
            self.memory.push(state, action, reward, next_state, done or self.collision)
        
        # Train
        if len(self.memory) > self.batch_size:
            loss = self.train()
            if loss and self.episode_step % 100 == 0:
                self.get_logger().info(f'Loss: {loss:.4f}, Epsilon: {self.epsilon:.4f}')
        
        # Update episode
        self.episode_step += 1
        
        # Check if episode is done
        if done or self.collision or self.episode_step > 1000:
            self.reset_episode()
    
    def reset_episode(self):
        """Reset episode"""
        self.episode += 1
        self.episode_step = 0
        self.collision = False
        self.last_distance_to_goal = None
        
        # Decay epsilon
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
        
        # Update target network
        if self.episode % self.target_update == 0:
            self.target_net.load_state_dict(self.policy_net.state_dict())
            self.get_logger().info(f'Episode {self.episode}: Target network updated')
        
        # Save model periodically
        if self.episode % 50 == 0:
            self.save_model()
    
    def save_model(self):
        """Save trained model"""
        torch.save({
            'episode': self.episode,
            'policy_net_state_dict': self.policy_net.state_dict(),
            'target_net_state_dict': self.target_net.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'epsilon': self.epsilon,
        }, f'dqn_model_episode_{self.episode}.pth')
        
        self.get_logger().info(f'Model saved at episode {self.episode}')
    
    def load_model(self, path):
        """Load trained model"""
        checkpoint = torch.load(path)
        self.policy_net.load_state_dict(checkpoint['policy_net_state_dict'])
        self.target_net.load_state_dict(checkpoint['target_net_state_dict'])
        self.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
        self.epsilon = checkpoint['epsilon']
        self.episode = checkpoint['episode']
        
        self.get_logger().info(f'Model loaded from {path}')


def main(args=None):
    rclpy.init(args=args)
    
    agent = DQNAgent()
    
    try:
        rclpy.spin(agent)
    except KeyboardInterrupt:
        pass
    finally:
        agent.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
