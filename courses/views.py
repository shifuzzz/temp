from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Course, Lesson, LearningMaterial, Enrollment, LessonProgress, Review
from .serializers import (
    CourseSerializer, LessonSerializer, LearningMaterialSerializer,
    EnrollmentSerializer, LessonProgressSerializer, ReviewSerializer
)

class CourseViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing course instances"""
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description']
    ordering_fields = ['title', 'created_at', 'difficulty']
    
    @action(detail=True, methods=['get'])
    def lessons(self, request, pk=None):
        """Get the lessons for a specific course"""
        course = self.get_object()
        lessons = Lesson.objects.filter(course=course)
        serializer = LessonSerializer(lessons, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def enroll(self, request, pk=None):
        """Enroll the current user in the course"""
        course = self.get_object()
        user = request.user
        
        # Check if the user is already enrolled
        if Enrollment.objects.filter(user=user, course=course).exists():
            return Response(
                {"detail": "You are already enrolled in this course."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create the enrollment
        enrollment = Enrollment.objects.create(user=user, course=course, status='enrolled')
        
        # Create lesson progress records for each lesson
        lessons = Lesson.objects.filter(course=course)
        for lesson in lessons:
            LessonProgress.objects.create(enrollment=enrollment, lesson=lesson)
        
        serializer = EnrollmentSerializer(enrollment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class LessonViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing lesson instances"""
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    @action(detail=True, methods=['get'])
    def materials(self, request, pk=None):
        """Get the learning materials for a specific lesson"""
        lesson = self.get_object()
        materials = LearningMaterial.objects.filter(lesson=lesson)
        serializer = LearningMaterialSerializer(materials, many=True)
        return Response(serializer.data)

class LearningMaterialViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing learning material instances"""
    queryset = LearningMaterial.objects.all()
    serializer_class = LearningMaterialSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class EnrollmentViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing enrollment instances"""
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter queryset to only show the current user's enrollments"""
        return Enrollment.objects.filter(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark the enrollment as completed"""
        enrollment = self.get_object()
        enrollment.status = 'completed'
        enrollment.completed_at = timezone.now()
        enrollment.progress = 100.0
        enrollment.save()
        serializer = self.get_serializer(enrollment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def drop(self, request, pk=None):
        """Mark the enrollment as dropped"""
        enrollment = self.get_object()
        enrollment.status = 'dropped'
        enrollment.save()
        serializer = self.get_serializer(enrollment)
        return Response(serializer.data)

class LessonProgressViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing lesson progress instances"""
    queryset = LessonProgress.objects.all()
    serializer_class = LessonProgressSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter queryset to only show the current user's lesson progress"""
        return LessonProgress.objects.filter(enrollment__user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Mark the lesson as started"""
        progress = self.get_object()
        if progress.status == 'not_started':
            progress.status = 'in_progress'
            progress.started_at = timezone.now()
            progress.save()
        serializer = self.get_serializer(progress)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark the lesson as completed"""
        progress = self.get_object()
        progress.status = 'completed'
        progress.progress = 100.0
        progress.completed_at = timezone.now()
        progress.save()
        
        # Update the enrollment progress
        enrollment = progress.enrollment
        total_lessons = Lesson.objects.filter(course=enrollment.course).count()
        completed_lessons = LessonProgress.objects.filter(
            enrollment=enrollment, status='completed'
        ).count()
        
        if total_lessons > 0:
            enrollment.progress = (completed_lessons / total_lessons) * 100
            if completed_lessons == total_lessons:
                enrollment.status = 'completed'
                enrollment.completed_at = timezone.now()
            else:
                enrollment.status = 'in_progress'
            enrollment.save()
        
        serializer = self.get_serializer(progress)
        return Response(serializer.data)

class ReviewViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing review instances"""
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        """Allow filtering by course"""
        queryset = Review.objects.all()
        course_id = self.request.query_params.get('course', None)
        if course_id is not None:
            queryset = queryset.filter(course_id=course_id)
        return queryset
    
    def perform_create(self, serializer):
        """Set the user to the current user when creating a new review"""
        serializer.save(user=self.request.user)