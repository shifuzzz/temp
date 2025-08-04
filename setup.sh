#!/bin/bash

# LearnPath Project Setup Script for Unix-based systems

echo -e "\n\033[1;36m===== LearnPath Project Setup =====\033[0m\n"

# Check if Python is installed
if command -v python3 &>/dev/null; then
    python_version=$(python3 --version)
    echo -e "\033[1;32mFound $python_version\033[0m"
else
    echo -e "\033[1;31mPython 3 is not installed. Please install Python 3.8+ and try again.\033[0m"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo -e "\n\033[1;33mCreating virtual environment...\033[0m"
    python3 -m venv venv
else
    echo -e "\n\033[1;32mVirtual environment already exists.\033[0m"
fi

# Activate virtual environment
echo -e "\n\033[1;33mActivating virtual environment...\033[0m"
source venv/bin/activate

# Install dependencies
echo -e "\n\033[1;33mInstalling dependencies...\033[0m"
pip install -r requirements.txt

# Apply migrations
echo -e "\n\033[1;33mApplying migrations...\033[0m"
python manage.py makemigrations
python manage.py migrate

# Ask if user wants to create sample data
echo -e "\n\033[1;36mDo you want to initialize the database with sample data? (y/n)\033[0m"
read -r create_sample_data

if [[ "$create_sample_data" =~ ^[Yy]$ ]]; then
    echo -e "\n\033[1;33mInitializing sample data...\033[0m"
    python manage.py shell < init_sample_data.py
fi

# Ask if user wants to create a superuser
echo -e "\n\033[1;36mDo you want to create a superuser? (y/n)\033[0m"
read -r create_superuser

if [[ "$create_superuser" =~ ^[Yy]$ ]]; then
    echo -e "\n\033[1;33mCreating superuser...\033[0m"
    python manage.py createsuperuser
fi

# Ask if user wants to run the development server
echo -e "\n\033[1;36mDo you want to start the development server? (y/n)\033[0m"
read -r start_server

if [[ "$start_server" =~ ^[Yy]$ ]]; then
    echo -e "\n\033[1;33mStarting development server...\033[0m"
    python manage.py runserver
else
    echo -e "\n\033[1;32mSetup complete! To start the server later, run: python manage.py runserver\033[0m"
    echo -e "\033[1;32mYou can access the admin interface at: http://127.0.0.1:8000/admin/\033[0m"
fi