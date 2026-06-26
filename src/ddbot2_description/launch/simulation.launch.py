import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    # 1. NEW PACKAGE NAME
    package_name = 'ddbot2_description'

    # 2. Paths
    pkg_path = get_package_share_directory(package_name)
    # Ensure this matches your new URDF filename
    xacro_file = os.path.join(pkg_path, 'urdf', 'ddbot2.urdf')
    world_path = os.path.join(pkg_path, 'worlds', 'ddbot.world')
    
    # Process URDF/Xacro
    robot_description_config = xacro.process_file(xacro_file)

    # 3. Robot State Publisher Node
    node_robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description_config.toxml(),
            'use_sim_time': True
        }]
    )

    # 4. Joint State Publisher (Keeps TF tree healthy for all 4 wheels)
    node_joint_state_publisher = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        parameters=[{'use_sim_time': True}]
    )

    # 5. Gazebo Launch (Loading your world with the /set_entity_state plugin)
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')]),
        launch_arguments={'world': world_path}.items()
    )

    # 6. Spawn Entity (Updated name to ddbot2)
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description', 
                   '-entity', 'ddbot2', 
                   '-z', '0.15', '-timeout', '120'], 
        output='screen'
    )

    # 7. Return everything
    return LaunchDescription([
        node_robot_state_publisher,
        node_joint_state_publisher,
        gazebo,
        spawn_entity
    ])
