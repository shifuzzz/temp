# LearnPath - Personalized Learning Path Recommendation Platform

## Overview
LearnPath is an educational platform that recommends personalized learning paths based on student goals, current skills, and career aspirations. The system uses AI to suggest specific courses, learning materials, and skill development priorities tailored to each student's unique profile.

## Features
- User profile creation with skills assessment
- Career goal setting and tracking
- AI-powered course and learning material recommendations
- Progress tracking and adaptive learning paths
- Feedback system to improve recommendations

## Technology Stack
- Frontend: React.js (planned)
- Backend: Python Django with Django REST Framework
- Database: SQLite (development) / PostgreSQL (production)
- Authentication: Django Authentication System
- AI Recommendation Engine: TensorFlow and scikit-learn

## Project Structure
```
learnpath/
├── learnpath/            # Django project settings
├── users/                # User profiles, skills, and preferences
├── courses/              # Course management and enrollment
├── recommendations/      # AI-powered recommendation system
├── client/               # Frontend application (to be implemented)
└── manage.py             # Django management script
```

## Getting Started

### Prerequisites
- Python 3.8+ (Must be installed on your system and added to PATH)
- pip (Python package manager)

### Installation
1. Clone the repository
2. Create a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate  # On Unix/MacOS
   venv\Scripts\activate    # On Windows (Command Prompt)
   venv\Scripts\Activate.ps1 # On Windows (PowerShell)
   ```
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Create necessary directories:
   ```
   mkdir -p static media
   ```
5. Apply migrations:
   ```
   python manage.py makemigrations
   python manage.py migrate
   ```

### Running the Application
1. Start the development server:
   ```
   python manage.py runserver
   ```
2. Access the application at http://localhost:8000

### Using the Setup Script (Windows)
Alternatively, you can use the provided setup script on Windows:
```
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

### Troubleshooting
- **Python not found**: Ensure Python is installed and added to your system PATH
- **Module not found errors**: Verify your virtual environment is activated and all dependencies are installed
- **Database errors**: Check that migrations have been applied correctly
- **Permission errors on Windows**: Run PowerShell as administrator or use the ExecutionPolicy Bypass flag
5. Create a superuser:
     ```
     python manage.py createsuperuser
     ```

6. (Optional) Initialize sample data:
    ```
    python init_sample_data.py
    ```
   python manage.py createsuperuser
   ```
6. Run the development server:
   ```
   python manage.py runserver
   ```
7. Access the admin interface at http://127.0.0.1:8000/admin/

## API Endpoints
- `/api/users/` - User management
- `/api/users/skills/` - Skill management
- `/api/users/preferences/` - User preferences
- `/api/courses/` - Course management
- `/api/courses/enrollments/` - Course enrollments
- `/api/recommendations/learning-paths/` - Personalized learning paths
- `/api/recommendations/recommendations/` - Course recommendations
- `/api/recommendations/career-paths/` - Career path information

## License
MIT