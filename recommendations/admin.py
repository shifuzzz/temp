from django.contrib import admin
from .models import LearningPath, PathItem, Recommendation, UserFeedback, CareerPath, CareerPathCourse

@admin.register(LearningPath)
class LearningPathAdmin(admin.ModelAdmin):
    """Admin configuration for the LearningPath model"""
    list_display = ('user', 'title', 'target_career', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username', 'user__email', 'title', 'target_career')

@admin.register(PathItem)
class PathItemAdmin(admin.ModelAdmin):
    """Admin configuration for the PathItem model"""
    list_display = ('learning_path', 'title', 'item_type', 'status', 'priority', 'order')
    list_filter = ('item_type', 'status', 'priority')
    search_fields = ('learning_path__user__username', 'title', 'description')

@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    """Admin configuration for the Recommendation model"""
    list_display = ('user', 'course', 'relevance_score', 'is_dismissed', 'created_at')
    list_filter = ('is_dismissed', 'created_at')
    search_fields = ('user__username', 'user__email', 'course__title', 'reason')

@admin.register(UserFeedback)
class UserFeedbackAdmin(admin.ModelAdmin):
    """Admin configuration for the UserFeedback model"""
    list_display = ('user', 'recommendation', 'feedback_type', 'created_at')
    list_filter = ('feedback_type', 'created_at')
    search_fields = ('user__username', 'user__email', 'comment')

@admin.register(CareerPath)
class CareerPathAdmin(admin.ModelAdmin):
    """Admin configuration for the CareerPath model"""
    list_display = ('title', 'created_at')
    search_fields = ('title', 'description')
    filter_horizontal = ('required_skills',)

@admin.register(CareerPathCourse)
class CareerPathCourseAdmin(admin.ModelAdmin):
    """Admin configuration for the CareerPathCourse model"""
    list_display = ('career_path', 'course', 'stage', 'order', 'is_required')
    list_filter = ('stage', 'is_required')
    search_fields = ('career_path__title', 'course__title')