#!/bin/bash
# usage: ./connect_speaker.sh AA:BB:CC:DD:EE:FF
export XDG_RUNTIME_DIR=/run/user/$(id -u)
sudo rfkill unblock bluetooth
bluetoothctl power on
bluetoothctl connect "$1"
sleep 3
pactl list short sinks | grep -i bluez || echo "No Bluetooth audio output yet. Wait a few seconds and rerun."
