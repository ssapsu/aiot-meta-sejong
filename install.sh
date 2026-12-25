#!/bin/bash

echo "🔧 Installing necessary packages..."
sudo apt-get update
sudo apt-get install -y curl


echo "📦 Fetching Mobius4 submodule..."
git submodule update --init

echo "🔨 Building Mobius4 image..."
docker compose build

echo "🚢 Creating Mobius4 Docker containers..."
docker compose up --no-start

echo -e "\n===========Result of Mobius Docker install==============\n"
docker compose ps
echo -e "\n========================================================\n"
