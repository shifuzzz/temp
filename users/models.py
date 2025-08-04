from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    """Custom user model for LearnPath platform"""
    email = models.EmailField(_('email address'), unique=True)
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    
    # Required fields for the user model
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    def __str__(self):
        return self.email

class Skill(models.Model):
    """Model to represent skills that users can have or acquire"""
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, blank=True)
    
    def __str__(self):
        return self.name

class UserSkill(models.Model):
    """Model to represent the relationship between users and skills"""
    PROFICIENCY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='skills')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    proficiency = models.CharField(max_length=20, choices=PROFICIENCY_CHOICES, default='beginner')
    verified = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ('user', 'skill')
    
    def __str__(self):
        return f"{self.user.username} - {self.skill.name} ({self.proficiency})"

class CareerGoal(models.Model):
    """Model to represent career goals that users can set"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='career_goals')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    target_date = models.DateField(null=True, blank=True)
    is_achieved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.title}"

class UserPreference(models.Model):
    """Model to store user preferences for learning"""
    LEARNING_STYLE_CHOICES = [
        ('visual', 'Visual'),
        ('auditory', 'Auditory'),
        ('reading', 'Reading/Writing'),
        ('kinesthetic', 'Kinesthetic'),
    ]
    
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
        ('challenging', 'Challenging'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')
    learning_style = models.CharField(max_length=20, choices=LEARNING_STYLE_CHOICES, blank=True)
    preferred_difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='medium')
    daily_study_time = models.PositiveIntegerField(help_text="Daily study time in minutes", default=60)
    interests = models.TextField(blank=True, help_text="Comma-separated list of interests")
    
    def __str__(self):
        return f"{self.user.username}'s preferences"