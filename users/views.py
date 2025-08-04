from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import Skill, UserSkill, CareerGoal, UserPreference
from .serializers import (
    UserSerializer, SkillSerializer, UserSkillSerializer,
    CareerGoalSerializer, UserPreferenceSerializer
)

User = get_user_model()

class UserViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing user instances"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    
    def get_permissions(self):
        """Allow users to edit their own profile, but only admins can list all users"""
        if self.action == 'retrieve' or self.action == 'update' or self.action == 'partial_update':
            permission_classes = [permissions.IsAuthenticated]
        else:
            permission_classes = [permissions.IsAdminUser]
        return [permission() for permission in permission_classes]
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get the current user's profile"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def skills(self, request, pk=None):
        """Get the skills for a specific user"""
        user = self.get_object()
        user_skills = UserSkill.objects.filter(user=user)
        serializer = UserSkillSerializer(user_skills, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def career_goals(self, request, pk=None):
        """Get the career goals for a specific user"""
        user = self.get_object()
        goals = CareerGoal.objects.filter(user=user)
        serializer = CareerGoalSerializer(goals, many=True)
        return Response(serializer.data)

class SkillViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing skill instances"""
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class UserSkillViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing user skill instances"""
    queryset = UserSkill.objects.all()
    serializer_class = UserSkillSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter queryset to only show the current user's skills"""
        return UserSkill.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Set the user to the current user when creating a new user skill"""
        serializer.save(user=self.request.user)

class CareerGoalViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing career goal instances"""
    queryset = CareerGoal.objects.all()
    serializer_class = CareerGoalSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter queryset to only show the current user's career goals"""
        return CareerGoal.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Set the user to the current user when creating a new career goal"""
        serializer.save(user=self.request.user)

class UserPreferenceViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing user preference instances"""
    queryset = UserPreference.objects.all()
    serializer_class = UserPreferenceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter queryset to only show the current user's preferences"""
        return UserPreference.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Set the user to the current user when creating new preferences"""
        # Check if the user already has preferences
        if UserPreference.objects.filter(user=self.request.user).exists():
            return Response(
                {"detail": "User preferences already exist. Use PUT or PATCH to update."},
                status=status.HTTP_400_BAD_REQUEST
            )
        serializer.save(user=self.request.user)