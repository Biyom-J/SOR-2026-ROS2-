#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from trajectory_msgs.msg import JointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint


class IKTrajectory(Node):

    def __init__(self):
        super().__init__("ik_trajectory")

        self.publisher = self.create_publisher(
            JointTrajectory,
            "/arm_controller/joint_trajectory",
            10
        )

        self.get_logger().info("IK Trajectory Node Started")

        # Wait 1 second before sending trajectory
        self.timer = self.create_timer(1.0, self.send_trajectory)

    def send_trajectory(self):

        trajectory = JointTrajectory()

        trajectory.joint_names = [
            "shoulder_pan_joint",
            "shoulder_lift_joint",
            "elbow_joint",
            "wrist_joint",
        ]

        point = JointTrajectoryPoint()

        point.positions = [
                            0.405,
                            -0.506,
                            1.550,
                            -1.044,
                        ]

        point.time_from_start.sec = 3

        trajectory.points.append(point)

        self.publisher.publish(trajectory)

        self.get_logger().info("Trajectory Published!")

        # Send only once
        self.timer.cancel()


def main(args=None):

    rclpy.init(args=args)

    node = IKTrajectory()

    # Keep node alive so timer can execute
    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == "__main__":
    main()