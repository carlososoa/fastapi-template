#!/bin/sh
set -e

echo "Waiting for DB..."
sleep 3

echo "Running alembic migrations..."
alembic upgrade head

echo "Starting app..."
python run.py
