# LearnPath Project Setup Script for Windows

Write-Host "\n===== LearnPath Project Setup =====\n" -ForegroundColor Cyan

# Check if Python is installed
try {
    $pythonVersion = python --version
    Write-Host "Found $pythonVersion" -ForegroundColor Green
}
catch {
    Write-Host "Python is not installed or not in PATH. Please install Python 3.8+ and try again." -ForegroundColor Red
    exit 1
}

# Create virtual environment if it doesn't exist
if (-not (Test-Path "venv")) {
    Write-Host "\nCreating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}
else {
    Write-Host "\nVirtual environment already exists." -ForegroundColor Green
}

# Activate virtual environment
Write-Host "\nActivating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\Activate

# Install dependencies
Write-Host "\nInstalling dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Apply migrations
Write-Host "\nApplying migrations..." -ForegroundColor Yellow
python manage.py makemigrations
python manage.py migrate

# Ask if user wants to create sample data
Write-Host "\nDo you want to initialize the database with sample data? (y/n)" -ForegroundColor Cyan
$createSampleData = Read-Host

if ($createSampleData -eq "y" -or $createSampleData -eq "Y") {
    Write-Host "\nInitializing sample data..." -ForegroundColor Yellow
    python init_sample_data.py
}

# Ask if user wants to create a superuser
Write-Host "\nDo you want to create a superuser? (y/n)" -ForegroundColor Cyan
$createSuperuser = Read-Host

if ($createSuperuser -eq "y" -or $createSuperuser -eq "Y") {
    Write-Host "\nCreating superuser..." -ForegroundColor Yellow
    python manage.py createsuperuser
}

# Ask if user wants to run the development server
Write-Host "\nDo you want to start the development server? (y/n)" -ForegroundColor Cyan
$startServer = Read-Host

if ($startServer -eq "y" -or $startServer -eq "Y") {
    Write-Host "\nStarting development server..." -ForegroundColor Yellow
    python manage.py runserver
}
else {
    Write-Host "\nSetup complete! To start the server later, run: python manage.py runserver" -ForegroundColor Green
    Write-Host "You can access the admin interface at: http://127.0.0.1:8000/admin/" -ForegroundColor Green
}