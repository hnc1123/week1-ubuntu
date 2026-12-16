#!/usr/bin/env python3
import rospy


def main():
    rospy.init_node("hello_ros", anonymous=True)
    rospy.loginfo("Hello, ROS!")
    print("Hello, ROS!")


if __name__ == "__main__":
    try:
        main()
        rospy.sleep(1)
    except rospy.ROSInterruptException:
        pass
