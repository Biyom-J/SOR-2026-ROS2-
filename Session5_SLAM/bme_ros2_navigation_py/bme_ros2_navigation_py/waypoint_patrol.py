#!/usr/bin/env python3
import math

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient

from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import FollowWaypoints

from tf_transformations import quaternion_from_euler

class WaypointPatrol(Node):

    def __init__(self):
        super().__init__("waypoint_patrol")

        self.get_logger().info("Starting Waypoint Patrol...")

        self._action_client = ActionClient(
            self,
            FollowWaypoints,
            "follow_waypoints"
        )

        self.get_logger().info("Waiting for Nav2 FollowWaypoints server...")

        self._action_client.wait_for_server()

        self.get_logger().info("Connected to Nav2!")
        self.waypoints = [
                                self.create_pose(1.4, -4.0, 0),
                                self.create_pose(-1.0, -8.0, 0),
                                self.create_pose(-2.5, -5.3, 0),
                            ]

        goal_msg = FollowWaypoints.Goal()
        goal_msg.poses = self.waypoints

        self.get_logger().info("Sending waypoints...")

        self._send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )

        self._send_goal_future.add_done_callback(self.goal_response_callback)
                
        
    def create_pose(self, x, y, yaw):

        pose = PoseStamped()

        pose.header.frame_id = "map"

        pose.pose.position.x = x
        pose.pose.position.y = y

        q = quaternion_from_euler(0, 0, yaw)

        pose.pose.orientation.x = q[0]
        pose.pose.orientation.y = q[1]
        pose.pose.orientation.z = q[2]
        pose.pose.orientation.w = q[3]

        return pose
    def feedback_callback(self, feedback_msg):
        feedback = feedback_msg.feedback
        self.get_logger().info(
            f"Current waypoint: {feedback.current_waypoint}"
        )
        
    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info("Goal rejected!")
            return
        self.get_logger().info("Goal accepted!")

        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.result_callback)

    def result_callback(self, future):
        self.get_logger().info("All waypoints reached!")
        rclpy.shutdown()


def main(args=None):
    rclpy.init(args=args)

    node = WaypointPatrol()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()