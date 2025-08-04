from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q
from .models import LearningPath, PathItem, Recommendation, UserFeedback, CareerPath, CareerPathCourse
from .serializers import (
    LearningPathSerializer, PathItemSerializer, RecommendationSerializer,
    UserFeedbackSerializer, CareerPathSerializer, CareerPathCourseSerializer
)
from .recommendation_engine import RecommendationEngine
from courses.models import Course, Enrollment
from users.models import UserSkill, Skill

class LearningPathViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing learning path instances"""
    queryset = LearningPath.objects.all()
    serializer_class = LearningPathSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter queryset to only show the current user's learning paths"""
        return LearningPath.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Set the user to the current user when creating a new learning path"""
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['get'])
    def items(self, request, pk=None):
        """Get the items for a specific learning path"""
        learning_path = self.get_object()
        items = PathItem.objects.filter(learning_path=learning_path)
        serializer = PathItemSerializer(items, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def generate(self, request, pk=None):
        """Generate a learning path based on user goals and skills"""
        learning_path = self.get_object()
        target_career = learning_path.target_career
        
        # Get the user's current skills
        user_skills = UserSkill.objects.filter(user=request.user)
        
        # Initialize the recommendation engine
        engine = RecommendationEngine()
        
        # Generate path items based on the target career and user skills
        recommended_items = engine.generate_learning_path(
            user=request.user,
            target_career=target_career,
            user_skills=user_skills
        )
        
        # Create path items
        for i, item in enumerate(recommended_items):
            PathItem.objects.create(
                learning_path=learning_path,
                title=item['title'],
                description=item['description'],
                item_type=item['type'],
                course_id=item.get('course_id'),
                skill_id=item.get('skill_id'),
                order=i + 1,
                priority=item.get('priority', 2),
                estimated_time=item.get('estimated_time')
            )
        
        # Return the updated learning path with items
        serializer = self.get_serializer(learning_path)
        return Response(serializer.data)

class PathItemViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing path item instances"""
    queryset = PathItem.objects.all()
    serializer_class = PathItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter queryset to only show items from the current user's learning paths"""
        return PathItem.objects.filter(learning_path__user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark a path item as completed"""
        item = self.get_object()
        item.status = 'completed'
        item.completed_at = timezone.now()
        item.save()
        
        # If the item is a course, check if all items in the learning path are completed
        if item.item_type == 'course' and item.course:
            # Ensure the user is enrolled in the course
            enrollment, created = Enrollment.objects.get_or_create(
                user=request.user,
                course=item.course,
                defaults={'status': 'enrolled'}
            )
            
            # Update the enrollment status if needed
            if enrollment.status != 'completed':
                enrollment.status = 'completed'
                enrollment.completed_at = timezone.now()
                enrollment.progress = 100.0
                enrollment.save()
        
        # Check if all items in the learning path are completed
        learning_path = item.learning_path
        total_items = PathItem.objects.filter(learning_path=learning_path).count()
        completed_items = PathItem.objects.filter(learning_path=learning_path, status='completed').count()
        
        if total_items > 0 and total_items == completed_items:
            learning_path.status = 'completed'
            learning_path.save()
        
        serializer = self.get_serializer(item)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def skip(self, request, pk=None):
        """Mark a path item as skipped"""
        item = self.get_object()
        item.status = 'skipped'
        item.save()
        serializer = self.get_serializer(item)
        return Response(serializer.data)

class RecommendationViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing recommendation instances"""
    queryset = Recommendation.objects.all()
    serializer_class = RecommendationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter queryset to only show the current user's recommendations"""
        return Recommendation.objects.filter(user=self.request.user, is_dismissed=False)
    
    @action(detail=False, methods=['post'])
    def generate(self, request):
        """Generate new recommendations for the current user"""
        # Initialize the recommendation engine
        engine = RecommendationEngine()
        
        # Get the user's current skills and enrollments
        user_skills = UserSkill.objects.filter(user=request.user)
        enrolled_courses = Enrollment.objects.filter(user=request.user).values_list('course_id', flat=True)
        
        # Generate recommendations
        recommendations = engine.generate_recommendations(
            user=request.user,
            user_skills=user_skills,
            exclude_course_ids=list(enrolled_courses)
        )
        
        # Create recommendation objects
        created_recommendations = []
        for rec in recommendations:
            recommendation, created = Recommendation.objects.get_or_create(
                user=request.user,
                course_id=rec['course_id'],
                defaults={
                    'relevance_score': rec['relevance_score'],
                    'reason': rec['reason']
                }
            )
            if not created:
                # Update existing recommendation
                recommendation.relevance_score = rec['relevance_score']
                recommendation.reason = rec['reason']
                recommendation.is_dismissed = False
                recommendation.save()
            created_recommendations.append(recommendation)
        
        serializer = self.get_serializer(created_recommendations, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def dismiss(self, request, pk=None):
        """Dismiss a recommendation"""
        recommendation = self.get_object()
        recommendation.is_dismissed = True
        recommendation.save()
        return Response(status=status.HTTP_204_NO_CONTENT)

class UserFeedbackViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing user feedback instances"""
    queryset = UserFeedback.objects.all()
    serializer_class = UserFeedbackSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter queryset to only show the current user's feedback"""
        return UserFeedback.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Set the user to the current user when creating new feedback"""
        serializer.save(user=self.request.user)

class CareerPathViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing career path instances"""
    queryset = CareerPath.objects.all()
    serializer_class = CareerPathSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    @action(detail=True, methods=['get'])
    def courses(self, request, pk=None):
        """Get the courses for a specific career path"""
        career_path = self.get_object()
        career_path_courses = CareerPathCourse.objects.filter(career_path=career_path)
        serializer = CareerPathCourseSerializer(career_path_courses, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def create_learning_path(self, request, pk=None):
        """Create a learning path based on this career path"""
        career_path = self.get_object()
        
        # Create a new learning path
        learning_path = LearningPath.objects.create(
            user=request.user,
            title=f"Path to {career_path.title}",
            description=f"Learning path based on the {career_path.title} career path",
            target_career=career_path.title
        )
        
        # Get the user's current skills
        user_skills = UserSkill.objects.filter(user=request.user)
        user_skill_ids = user_skills.values_list('skill_id', flat=True)
        
        # Get the career path courses
        career_path_courses = CareerPathCourse.objects.filter(career_path=career_path).order_by('stage', 'order')
        
        # Create path items for each course in the career path
        for i, cpc in enumerate(career_path_courses):
            # Skip courses that teach skills the user already has, unless they're required
            if not cpc.is_required:
                course_skills = cpc.course.skills_taught.all()
                if all(skill.id in user_skill_ids for skill in course_skills):
                    continue
            
            PathItem.objects.create(
                learning_path=learning_path,
                title=cpc.course.title,
                description=cpc.course.description,
                item_type='course',
                course=cpc.course,
                order=i + 1,
                priority=1 if cpc.is_required else 2,
                estimated_time=cpc.course.duration
            )
        
        # Add skill milestones for required skills not covered by courses
        required_skills = career_path.required_skills.all()
        for skill in required_skills:
            if skill.id not in user_skill_ids:
                # Check if this skill is already covered by a course in the path
                skill_covered = False
                for item in PathItem.objects.filter(learning_path=learning_path, item_type='course'):
                    if item.course and skill in item.course.skills_taught.all():
                        skill_covered = True
                        break
                
                if not skill_covered:
                    # Add a skill milestone
                    PathItem.objects.create(
                        learning_path=learning_path,
                        title=f"Acquire {skill.name} skill",
                        description=f"Develop proficiency in {skill.name}",
                        item_type='skill',
                        skill=skill,
                        order=PathItem.objects.filter(learning_path=learning_path).count() + 1,
                        priority=1
                    )
        
        serializer = LearningPathSerializer(learning_path)
        return Response(serializer.data, status=status.HTTP_201_CREATED)