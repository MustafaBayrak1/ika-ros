#!/bin/bash
# Kullanım: arac/ros.sh '<komut>'
# Komutu ugv-ros konteynerinde, ROS ortamı ve test_ws katmanı yüklenmiş olarak çalıştırır.
# ugv-ros deposunda hiçbir şey derlenmez; ROS_DOMAIN_ID varsayılanı 42 (robotlar 1, 2, ...).
TWS=/home/ida/ika-ros/docs/BAYRAK/Dersler/revize/test_ws
export PATH=/home/ida/ugv-ros/.devbox/nix/profile/default/bin:$PATH
exec distrobox-enter --name gemstone-ugv-ros --no-workdir -- bash -c "source /opt/ros/jazzy/setup.bash; source /home/workdir/install/setup.bash; if [ -f $TWS/install/setup.bash ]; then source $TWS/install/setup.bash; fi; export ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-42}; export ROS_LOG_DIR=/tmp/claude-1000/roslog; $1"
