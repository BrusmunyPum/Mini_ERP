#!/bin/bash

# 1. API (Backend) Structure - FastAPI
# Enforcing: Models, Controllers, Schemas, Services, Repositories, Core
mkdir -p api/app/core
mkdir -p api/app/models
mkdir -p api/app/schemas
mkdir -p api/app/repositories
mkdir -p api/app/services
mkdir -p api/app/controllers
mkdir -p api/tests

# Create placeholder files for Python packages
touch api/app/__init__.py
touch api/app/core/__init__.py
touch api/app/models/__init__.py
touch api/app/schemas/__init__.py
touch api/app/repositories/__init__.py
touch api/app/services/__init__.py
touch api/app/controllers/__init__.py

# Entry points and config
touch api/main.py
touch api/requirements.txt
touch api/Dockerfile

touch web/Dockerfile

# 3. Root Config
touch docker-compose.yml
touch README.md
touch .gitignore
touch .editorconfig

echo "ControlERP Monorepo Structure Created Successfully."