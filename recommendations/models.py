from django.db import models
from django.conf import settings
from courses.models import Course
from users.models import Skill

class LearningPath(models.Model):
    """Model to represent a personalized learning path for a user"""
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('archived', 'Archived'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='learning_paths')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    target_career = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username}'s path to {self.target_career}"

class PathItem(models.Model):
    """Model to represent items within a learning path"""
    TYPE_CHOICES = [
        ('course', 'Course'),
        ('skill', 'Skill'),
        ('milestone', 'Milestone'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('skipped', 'Skipped'),
    ]
    
    learning_path = models.ForeignKey(LearningPath, on_delete=models.CASCADE, related_name='items')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    item_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True)
    skill = models.ForeignKey(Skill, on_delete=models.SET_NULL, null=True, blank=True)
    order = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.PositiveSmallIntegerField(default=2, help_text="Priority from 1 (highest) to 5 (lowest)")
    estimated_time = models.PositiveIntegerField(help_text="Estimated time in minutes", null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['order']
        unique_together = ['learning_path', 'order']
    
    def __str__(self):
        return f"{self.learning_path.title} - {self.title}"

class Recommendation(models.Model):
    """Model to store course recommendations for users"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recommendations')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    relevance_score = models.FloatField(help_text="Score from 0 to 1 indicating relevance")
    reason = models.TextField(help_text="Explanation for why this course was recommended")
    created_at = models.DateTimeField(auto_now_add=True)
    is_dismissed = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['user', 'course']
    
    def __str__(self):
        return f"{self.user.username} - {self.course.title}"

class UserFeedback(models.Model):
    """Model to store user feedback on recommendations"""
    FEEDBACK_CHOICES = [
        ('helpful', 'Helpful'),
        ('not_helpful', 'Not Helpful'),
        ('already_know', 'Already Know'),
        ('too_difficult', 'Too Difficult'),
        ('too_easy', 'Too Easy'),
        ('not_relevant', 'Not Relevant'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    recommendation = models.ForeignKey(Recommendation, on_delete=models.CASCADE, related_name='feedback')
    feedback_type = models.CharField(max_length=20, choices=FEEDBACK_CHOICES)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.recommendation.course.title} - {self.feedback_type}"

class CareerPath(models.Model):
    """Model to represent predefined career paths"""
    title = models.CharField(max_length=200)
    description = models.TextField()
    required_skills = models.ManyToManyField(Skill, related_name='required_for_careers')
    recommended_courses = models.ManyToManyField(Course, through='CareerPathCourse')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title

class CareerPathCourse(models.Model):
    """Model to represent the relationship between career paths and courses"""
    STAGE_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    
    career_path = models.ForeignKey(CareerPath, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='beginner')
    order = models.PositiveIntegerField()
    is_required = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['stage', 'order']
        unique_together = ['career_path', 'course']
    
    def __str__(self):
        return f"{self.career_path.title} - {self.course.title}"