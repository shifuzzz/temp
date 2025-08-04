import os
import django
import random
from datetime import datetime, timedelta

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'learnpath.settings')
django.setup()

# Import models after Django setup
from django.contrib.auth.models import User
from users.models import Skill, UserSkill, CareerGoal, UserPreference
from courses.models import Course, Lesson, LearningMaterial, Enrollment
from recommendations.models import CareerPath, CareerPathCourse, LearningPath, PathItem

def create_sample_users():
    """Create sample users"""
    print("Creating sample users...")
    users = []
    
    # Create superuser if it doesn't exist
    if not User.objects.filter(username='admin').exists():
        admin = User.objects.create_superuser('admin', 'admin@example.com', 'adminpassword')
        users.append(admin)
        print("Created superuser: admin")
    
    # Create regular users
    for i in range(1, 6):
        username = f'user{i}'
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                email=f'{username}@example.com',
                password='password123',
                first_name=f'User{i}',
                last_name='Test'
            )
            users.append(user)
            print(f"Created user: {username}")
    
    return users

def create_sample_skills():
    """Create sample skills"""
    print("Creating sample skills...")
    skills = []
    
    skill_data = [
        {'name': 'Python', 'description': 'General-purpose programming language', 'category': 'Programming'},
        {'name': 'JavaScript', 'description': 'Programming language for web development', 'category': 'Programming'},
        {'name': 'HTML/CSS', 'description': 'Markup and styling languages for web pages', 'category': 'Web Development'},
        {'name': 'React', 'description': 'JavaScript library for building user interfaces', 'category': 'Web Development'},
        {'name': 'Django', 'description': 'Python web framework', 'category': 'Web Development'},
        {'name': 'Data Analysis', 'description': 'Analyzing data to find patterns and insights', 'category': 'Data Science'},
        {'name': 'Machine Learning', 'description': 'Building systems that learn from data', 'category': 'Data Science'},
        {'name': 'SQL', 'description': 'Language for managing databases', 'category': 'Database'},
        {'name': 'Git', 'description': 'Version control system', 'category': 'Tools'},
        {'name': 'Docker', 'description': 'Platform for developing and deploying applications', 'category': 'DevOps'},
    ]
    
    for data in skill_data:
        skill, created = Skill.objects.get_or_create(
            name=data['name'],
            defaults={
                'description': data['description'],
                'category': data['category']
            }
        )
        skills.append(skill)
        if created:
            print(f"Created skill: {skill.name}")
    
    return skills

def create_sample_courses(skills):
    """Create sample courses"""
    print("Creating sample courses...")
    courses = []
    
    course_data = [
        {
            'title': 'Introduction to Python',
            'description': 'Learn the basics of Python programming',
            'difficulty': 'Beginner',
            'duration': 20,
            'skills_taught': ['Python'],
            'prerequisites': []
        },
        {
            'title': 'Advanced Python',
            'description': 'Take your Python skills to the next level',
            'difficulty': 'Intermediate',
            'duration': 30,
            'skills_taught': ['Python'],
            'prerequisites': ['Python']
        },
        {
            'title': 'Web Development with Django',
            'description': 'Build web applications with Django',
            'difficulty': 'Intermediate',
            'duration': 40,
            'skills_taught': ['Django', 'Python', 'HTML/CSS'],
            'prerequisites': ['Python', 'HTML/CSS']
        },
        {
            'title': 'Frontend Development with React',
            'description': 'Create interactive UIs with React',
            'difficulty': 'Intermediate',
            'duration': 35,
            'skills_taught': ['React', 'JavaScript'],
            'prerequisites': ['JavaScript', 'HTML/CSS']
        },
        {
            'title': 'Introduction to Machine Learning',
            'description': 'Learn the fundamentals of machine learning',
            'difficulty': 'Advanced',
            'duration': 50,
            'skills_taught': ['Machine Learning', 'Python'],
            'prerequisites': ['Python', 'Data Analysis']
        },
        {
            'title': 'Data Analysis with Python',
            'description': 'Analyze data using Python libraries',
            'difficulty': 'Intermediate',
            'duration': 25,
            'skills_taught': ['Data Analysis', 'Python'],
            'prerequisites': ['Python']
        },
        {
            'title': 'Database Design with SQL',
            'description': 'Learn to design and query databases',
            'difficulty': 'Beginner',
            'duration': 15,
            'skills_taught': ['SQL'],
            'prerequisites': []
        },
        {
            'title': 'DevOps Essentials',
            'description': 'Learn essential DevOps practices',
            'difficulty': 'Intermediate',
            'duration': 30,
            'skills_taught': ['Docker', 'Git'],
            'prerequisites': ['Git']
        },
    ]
    
    for data in course_data:
        course, created = Course.objects.get_or_create(
            title=data['title'],
            defaults={
                'description': data['description'],
                'difficulty': data['difficulty'],
                'duration': data['duration'],
            }
        )
        
        # Add skills taught
        for skill_name in data['skills_taught']:
            skill = next((s for s in skills if s.name == skill_name), None)
            if skill:
                course.skills_taught.add(skill)
        
        # Add prerequisites
        for prereq_name in data['prerequisites']:
            prereq = next((s for s in skills if s.name == prereq_name), None)
            if prereq:
                course.prerequisites.add(prereq)
        
        # Create lessons for the course
        if created:
            for i in range(1, 6):
                lesson = Lesson.objects.create(
                    course=course,
                    title=f'Lesson {i}: {course.title}',
                    description=f'Description for Lesson {i} of {course.title}',
                    order=i,
                    duration=course.duration // 5
                )
                
                # Create learning materials for the lesson
                material_types = ['Video', 'Article', 'Quiz', 'Exercise']
                for j in range(1, 4):
                    material_type = random.choice(material_types)
                    LearningMaterial.objects.create(
                        lesson=lesson,
                        title=f'{material_type} {j} for {lesson.title}',
                        description=f'Description for {material_type} {j}',
                        material_type=material_type,
                        content=f'Content for {material_type} {j}',
                        order=j
                    )
            
            print(f"Created course: {course.title} with lessons and materials")
        
        courses.append(course)
    
    return courses

def create_career_paths(skills, courses):
    """Create sample career paths"""
    print("Creating sample career paths...")
    career_paths = []
    
    career_path_data = [
        {
            'title': 'Full Stack Developer',
            'description': 'Become a full stack web developer',
            'required_skills': ['Python', 'JavaScript', 'HTML/CSS', 'React', 'Django', 'SQL', 'Git'],
            'courses': [
                {'title': 'Introduction to Python', 'stage': 'Beginner', 'order': 1, 'required': True},
                {'title': 'Web Development with Django', 'stage': 'Intermediate', 'order': 3, 'required': True},
                {'title': 'Frontend Development with React', 'stage': 'Intermediate', 'order': 4, 'required': True},
                {'title': 'Database Design with SQL', 'stage': 'Beginner', 'order': 2, 'required': True},
                {'title': 'DevOps Essentials', 'stage': 'Advanced', 'order': 5, 'required': False},
            ]
        },
        {
            'title': 'Data Scientist',
            'description': 'Become a data scientist',
            'required_skills': ['Python', 'Data Analysis', 'Machine Learning', 'SQL'],
            'courses': [
                {'title': 'Introduction to Python', 'stage': 'Beginner', 'order': 1, 'required': True},
                {'title': 'Data Analysis with Python', 'stage': 'Intermediate', 'order': 2, 'required': True},
                {'title': 'Introduction to Machine Learning', 'stage': 'Advanced', 'order': 3, 'required': True},
                {'title': 'Database Design with SQL', 'stage': 'Beginner', 'order': 2, 'required': True},
            ]
        },
        {
            'title': 'Backend Developer',
            'description': 'Become a backend developer',
            'required_skills': ['Python', 'Django', 'SQL', 'Git', 'Docker'],
            'courses': [
                {'title': 'Introduction to Python', 'stage': 'Beginner', 'order': 1, 'required': True},
                {'title': 'Advanced Python', 'stage': 'Intermediate', 'order': 2, 'required': True},
                {'title': 'Web Development with Django', 'stage': 'Intermediate', 'order': 3, 'required': True},
                {'title': 'Database Design with SQL', 'stage': 'Beginner', 'order': 2, 'required': True},
                {'title': 'DevOps Essentials', 'stage': 'Advanced', 'order': 4, 'required': False},
            ]
        },
    ]
    
    for data in career_path_data:
        career_path, created = CareerPath.objects.get_or_create(
            title=data['title'],
            defaults={
                'description': data['description'],
            }
        )
        
        # Add required skills
        for skill_name in data['required_skills']:
            skill = next((s for s in skills if s.name == skill_name), None)
            if skill:
                career_path.required_skills.add(skill)
        
        # Add courses to career path
        for course_data in data['courses']:
            course = next((c for c in courses if c.title == course_data['title']), None)
            if course:
                CareerPathCourse.objects.get_or_create(
                    career_path=career_path,
                    course=course,
                    defaults={
                        'stage': course_data['stage'],
                        'order': course_data['order'],
                        'is_required': course_data['required']
                    }
                )
        
        if created:
            print(f"Created career path: {career_path.title}")
        
        career_paths.append(career_path)
    
    return career_paths

def create_user_data(users, skills, courses, career_paths):
    """Create user-related data (skills, preferences, enrollments, etc.)"""
    print("Creating user-related data...")
    
    learning_styles = ['Visual', 'Auditory', 'Reading/Writing', 'Kinesthetic']
    difficulties = ['Beginner', 'Intermediate', 'Advanced']
    
    for user in users:
        if user.username == 'admin':
            continue
        
        # Create user skills
        user_skills = []
        for _ in range(random.randint(2, 5)):
            skill = random.choice(skills)
            proficiency = random.randint(1, 5)
            user_skill, created = UserSkill.objects.get_or_create(
                user=user,
                skill=skill,
                defaults={'proficiency': proficiency}
            )
            user_skills.append(user_skill)
            if created:
                print(f"Added skill {skill.name} (proficiency: {proficiency}) to {user.username}")
        
        # Create user preferences
        learning_style = random.choice(learning_styles)
        preferred_difficulty = random.choice(difficulties)
        daily_study_time = random.randint(30, 120)
        
        user_pref, created = UserPreference.objects.get_or_create(
            user=user,
            defaults={
                'learning_style': learning_style,
                'preferred_difficulty': preferred_difficulty,
                'daily_study_time': daily_study_time,
                'interests': 'Sample interests for testing'
            }
        )
        if created:
            print(f"Created preferences for {user.username}")
        
        # Create career goals
        career_path = random.choice(career_paths)
        target_date = datetime.now() + timedelta(days=random.randint(180, 730))
        
        career_goal, created = CareerGoal.objects.get_or_create(
            user=user,
            title=f"Become a {career_path.title}",
            defaults={
                'description': f"I want to become a {career_path.title} by {target_date.strftime('%B %Y')}",
                'target_date': target_date
            }
        )
        if created:
            print(f"Created career goal for {user.username}: {career_goal.title}")
        
        # Create enrollments
        for _ in range(random.randint(1, 3)):
            course = random.choice(courses)
            status_choices = ['Not Started', 'In Progress', 'Completed']
            status = random.choice(status_choices)
            progress = 0
            if status == 'In Progress':
                progress = random.randint(10, 90)
            elif status == 'Completed':
                progress = 100
            
            enrollment, created = Enrollment.objects.get_or_create(
                user=user,
                course=course,
                defaults={
                    'status': status,
                    'progress': progress
                }
            )
            if created:
                print(f"Enrolled {user.username} in {course.title} ({status}, {progress}%)")
        
        # Create learning path
        learning_path, created = LearningPath.objects.get_or_create(
            user=user,
            title=f"Path to {career_path.title}",
            defaults={
                'description': f"Personalized learning path to become a {career_path.title}",
                'target_career': career_path.title,
                'status': 'Active'
            }
        )
        
        if created:
            print(f"Created learning path for {user.username}: {learning_path.title}")
            
            # Add path items
            order = 1
            for course_path in CareerPathCourse.objects.filter(career_path=career_path).order_by('order'):
                PathItem.objects.create(
                    learning_path=learning_path,
                    title=course_path.course.title,
                    description=course_path.course.description,
                    item_type='Course',
                    course=course_path.course,
                    order=order,
                    status='Not Started',
                    priority='High' if course_path.is_required else 'Medium',
                    estimated_time=course_path.course.duration
                )
                order += 1
                print(f"Added {course_path.course.title} to {user.username}'s learning path")

def main():
    """Main function to create sample data"""
    print("Initializing sample data...")
    
    users = create_sample_users()
    skills = create_sample_skills()
    courses = create_sample_courses(skills)
    career_paths = create_career_paths(skills, courses)
    create_user_data(users, skills, courses, career_paths)
    
    print("\nSample data initialization complete!")
    print("\nYou can now log in with the following credentials:")
    print("Admin: username='admin', password='adminpassword'")

    print("Regular users: username='user1' through 'user5', password='password123'")


if __name__ == "__main__":
    main()