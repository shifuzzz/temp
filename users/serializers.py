from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Skill, UserSkill, CareerGoal, UserPreference

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    """Serializer for the User model"""
    password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'first_name', 'last_name', 'bio', 'profile_picture']
        extra_kwargs = {'password': {'write_only': True}}
    
    def create(self, validated_data):
        """Create a new user with encrypted password"""
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            bio=validated_data.get('bio', ''),
            profile_picture=validated_data.get('profile_picture', None),
        )
        return user

class SkillSerializer(serializers.ModelSerializer):
    """Serializer for the Skill model"""
    class Meta:
        model = Skill
        fields = ['id', 'name', 'description', 'category']

class UserSkillSerializer(serializers.ModelSerializer):
    """Serializer for the UserSkill model"""
    skill_name = serializers.CharField(source='skill.name', read_only=True)
    skill_category = serializers.CharField(source='skill.category', read_only=True)
    
    class Meta:
        model = UserSkill
        fields = ['id', 'user', 'skill', 'skill_name', 'skill_category', 'proficiency', 'verified']
        read_only_fields = ['user', 'verified']

class CareerGoalSerializer(serializers.ModelSerializer):
    """Serializer for the CareerGoal model"""
    class Meta:
        model = CareerGoal
        fields = ['id', 'user', 'title', 'description', 'target_date', 'is_achieved', 'created_at', 'updated_at']
        read_only_fields = ['user', 'created_at', 'updated_at']

class UserPreferenceSerializer(serializers.ModelSerializer):
    """Serializer for the UserPreference model"""
    class Meta:
        model = UserPreference
        fields = ['id', 'user', 'learning_style', 'preferred_difficulty', 'daily_study_time', 'interests']
        read_only_fields = ['user']