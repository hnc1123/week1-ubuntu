cmake_minimum_required(VERSION 3.0.2)
project(beginner_tutorials)

find_package(catkin REQUIRED COMPONENTS
  roscpp
  rospy
  std_msgs
  message_generation
)

add_service_files(
  FILES
  AddTwoInts.srv
)

generate_messages(
  DEPENDENCIES
  std_msgs
)

catkin_package(
  CATKIN_DEPENDS message_runtime
)

catkin_install_python(PROGRAMS
  scripts/hello_ros.py
  scripts/talker.py
  scripts/listener.py
  scripts/add_two_ints_server.py
  scripts/add_two_ints_client.py
  scripts/pose_to_tf.py
  scripts/odom_to_tf.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
