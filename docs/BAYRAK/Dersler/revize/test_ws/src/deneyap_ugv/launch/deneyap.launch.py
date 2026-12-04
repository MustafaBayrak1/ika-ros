from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='deneyap_ugv', executable='durum_yayinci',
             parameters=[{'grup_adi': 'Kartallar'}]),
        Node(package='deneyap_ugv', executable='cizgi_izleyici'),
    ])
