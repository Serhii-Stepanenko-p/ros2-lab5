cmake_minimum_required(VERSION 3.20)
project(lab5_sim_test)

find_package(ament_cmake REQUIRED)

install(DIRECTORY launch worlds config DESTINATION share/${PROJECT_NAME})
install(PROGRAMS scripts/move_test.py DESTINATION lib/${PROJECT_NAME})

ament_package()
