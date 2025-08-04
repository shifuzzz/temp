from rest_framework import serializers
from .models import Course, Lesson, LearningMaterial, Enrollment, LessonProgress, Review
from users.models import Skill

class SkillSerializer(serializers.ModelSerializer):
    """Serializer for the Skill model"""
    class Meta:
        model = Skill
        fields = ['id', 'name', 'category']

class LearningMaterialSerializer(serializers.ModelSerializer):
    """Serializer for the LearningMaterial model"""
    class Meta:
        model = LearningMaterial
        fields = ['id', 'lesson', 'title', 'description', 'material_type', 'content', 'file', 'order']

class LessonSerializer(serializers.ModelSerializer):
    """Serializer for the Lesson model"""
    materials = LearningMaterialSerializer(many=True, read_only=True)
    
    class Meta:
        model = Lesson
        fields = ['id', 'course', 'title', 'description', 'order', 'duration', 'materials']

class CourseSerializer(serializers.ModelSerializer):
    """Serializer for the Course model"""
    lessons = LessonSerializer(many=True, read_only=True)
    skills_taught = SkillSerializer(many=True, read_only=True)
    prerequisites = SkillSerializer(many=True, read_only=True)
    average_rating = serializers.SerializerMethodField()
    
    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'thumbnail', 'difficulty', 'duration', 
                  'skills_taught', 'prerequisites', 'lessons', 'average_rating', 'created_at']
    
    def get_average_rating(self, obj):
        """Calculate the average rating for the course"""
        reviews = obj.reviews.all()
        if reviews.exists():
            return sum(review.rating for review in reviews) / reviews.count()
        return None

class LessonProgressSerializer(serializers.ModelSerializer):
    """Serializer for the LessonProgress model"""
    lesson_title = serializers.CharField(source='lesson.title', read_only=True)
    
    class Meta:
        model = LessonProgress
        fields = ['id', 'enrollment', 'lesson', 'lesson_title', 'status', 'progress', 'started_at', 'completed_at']
        read_only_fields = ['enrollment', 'started_at', 'completed_at']

class EnrollmentSerializer(serializers.ModelSerializer):
    """Serializer for the Enrollment model"""
    course_title = serializers.CharField(source='course.title', read_only=True)
    lesson_progress = LessonProgressSerializer(many=True, read_only=True)
    
    class Meta:
        model = Enrollment
        fields = ['id', 'user', 'course', 'course_title', 'status', 'progress', 
                  'enrolled_at', 'completed_at', 'lesson_progress']
        read_only_fields = ['user', 'enrolled_at', 'completed_at']

class ReviewSerializer(serializers.ModelSerializer):
    """Serializer for the Review model"""
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Review
        fields = ['id', 'user', 'username', 'course', 'rating', 'comment', 'created_at']
        read_only_fields = ['user', 'created_at']