cmake_minimum_required(VERSION 3.8)
project(ddbot_description)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Find dependencies
find_package(ament_cmake REQUIRED)
# Required to support your Python tracking nodes within a C++ package
find_package(ament_cmake_python REQUIRED) 

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

# Install directories for the launch, urdf, and meshes
# This ensures they appear in the /install folder after colcon build
# Install directories for the launch, urdf, and meshes
install(DIRECTORY launch urdf meshes worlds
  DESTINATION share/${PROJECT_NAME}
)



# Install Python scripts (like your obstacle tracker)
# This assumes your script is in a folder named 'scripts' or similar
install(PROGRAMS
  scripts/obstacle_mover.py
  scripts/obstacle_tracker.py
  scripts/target_follower.py  # Add this line here
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
