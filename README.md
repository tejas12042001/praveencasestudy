1. Before pulling the new repository structure, navigate to your workspace source folder and remove any old copies of the description package to avoid compilation conflicts

    cd ~/robot_ws/src

    rm -rf ddbot2_description

2. Clone the Main Target Branch
   git clone -b main https://github.com/tejas12042001/praveencasestudy.git

3. Map the Gazebo Environment Paths

   echo "export GAZEBO_MODEL_PATH=\$GAZEBO_MODEL_PATH:~/robot_ws/src" >> ~/.bashrc
4. Compile the Workspace Packages
   
   cd ~/robot_ws

   rm -rf build/ install/ log/

   colcon build --symlink-install

   source install/setup.bash

5. Launch the Simulation Environment

   ros2 launch ddbot2_description simulation.launch.py

6. Run the Autonomous Avoidance Tracker in 2nd terminal
   
   cd ~/robot_ws

   source install/setup.bash

   ros2 run ddbot2_description obstacle_avoidance_follower.py

7. Activate the Dynamic Obstacle Script

      cd ~/robot_ws

      source install/setup.bash

      ros2 run ddbot2_description obstacle_mover.py
   
