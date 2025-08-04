from rest_framework import serializers
from .models import LearningPath, PathItem, Recommendation, UserFeedback, CareerPath, CareerPathCourse
from courses.serializers import CourseSerializer
from users.serializers import SkillSerializer

class PathItemSerializer(serializers.ModelSerializer):
    """Serializer for the PathItem model"""
    course_details = CourseSerializer(source='course', read_only=True)
    skill_details = SkillSerializer(source='skill', read_only=True)
    
    class Meta:
        model = PathItem
        fields = ['id', 'learning_path', 'title', 'description', 'item_type', 
                  'course', 'course_details', 'skill', 'skill_details', 'order', 
                  'status', 'priority', 'estimated_time', 'completed_at']
        read_only_fields = ['completed_at']

class LearningPathSerializer(serializers.ModelSerializer):
    """Serializer for the LearningPath model"""
    items = PathItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = LearningPath
        fields = ['id', 'user', 'title', 'description', 'target_career', 'status', 'created_at', 'updated_at', 'items']
        read_only_fields = ['user', 'created_at', 'updated_at']

class RecommendationSerializer(serializers.ModelSerializer):
    """Serializer for the Recommendation model"""
    course_details = CourseSerializer(source='course', read_only=True)
    
    class Meta:
        model = Recommendation
        fields = ['id', 'user', 'course', 'course_details', 'relevance_score', 'reason', 'created_at', 'is_dismissed']
        read_only_fields = ['user', 'created_at']

class UserFeedbackSerializer(serializers.ModelSerializer):
    """Serializer for the UserFeedback model"""
    class Meta:
        model = UserFeedback
        fields = ['id', 'user', 'recommendation', 'feedback_type', 'comment', 'created_at']
        read_only_fields = ['user', 'created_at']

class CareerPathCourseSerializer(serializers.ModelSerializer):
    """Serializer for the CareerPathCourse model"""
    course_details = CourseSerializer(source='course', read_only=True)
    
    class Meta:
        model = CareerPathCourse
        fields = ['id', 'career_path', 'course', 'course_details', 'stage', 'order', 'is_required']

class CareerPathSerializer(serializers.ModelSerializer):
    """Serializer for the CareerPath model"""
    required_skills = SkillSerializer(many=True, read_only=True)
    
    class Meta:
        model = CareerPath
        fields = ['id', 'title', 'description', 'required_skills', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']