#!/usr/bin/env python3
import sys
import rospy
from beginner_tutorials.srv import AddTwoInts


def add_two_ints_client(x, y):
    rospy.wait_for_service("add_two_ints")
    try:
        add_two_ints = rospy.ServiceProxy("add_two_ints", AddTwoInts)
        resp = add_two_ints(x, y)
        return resp.sum
    except rospy.ServiceException as e:
        print("Service call failed: %s" % e)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        x = int(sys.argv[1])
        y = int(sys.argv[2])
    else:
        print("Usage: add_two_ints_client.py X Y")
        sys.exit(1)

    print("Requesting %d + %d" % (x, y))
    result = add_two_ints_client(x, y)
    print("%d + %d = %d" % (x, y, result))
