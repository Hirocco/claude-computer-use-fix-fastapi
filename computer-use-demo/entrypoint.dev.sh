#!/bin/bash
set -e

# Naprawa uprawnień
cd /home/computeruse/computer_use_demo/image
find . -type f -name "*.sh" -exec sed -i 's/\r$//' {} +
find . -type f -name "*.sh" -exec chmod +x {} +

# Start środowiska graficznego
echo "🖥️  Starting Desktop Environment..."
./start_all.sh &
./novnc_startup.sh &

sleep 2

# Start FastAPI
cd /home/computeruse/computer_use_demo
echo "🚀 Starting FastAPI Backend..."
exec python -m uvicorn computer_use_demo.api.controller:app --host 0.0.0.0 --port 8080 --reload