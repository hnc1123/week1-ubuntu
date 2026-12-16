#!/usr/bin/env python3
import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped
from tf.transformations import quaternion_from_euler
from turtlesim.msg import Pose

x0 = None
y0 = None


def pose_callback(msg):
    global x0, y0
    if x0 is None:
        x0 = msg.x
        y0 = msg.y

    t = TransformStamped()
    t.header.stamp = rospy.Time.now()
    t.header.frame_id = "odom"
    t.child_frame_id = "base_link"
    t.transform.translation.x = msg.x - x0
    t.transform.translation.y = msg.y - y0
    t.transform.translation.z = 0.0
    q = quaternion_from_euler(0.0, 0.0, msg.theta)
    t.transform.rotation.x = q[0]
    t.transform.rotation.y = q[1]
    t.transform.rotation.z = q[2]
    t.transform.rotation.w = q[3]
    broadcaster.sendTransform(t)


if __name__ == "__main__":
    rospy.init_node("pose_to_tf")
    broadcaster = tf2_ros.TransformBroadcaster()
    rospy.Subscriber("/turtle1/pose", Pose, pose_callback)
    rospy.spin()
