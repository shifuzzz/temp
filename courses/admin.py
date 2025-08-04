from django.contrib import admin
from .models import Course, Lesson, LearningMaterial, Enrollment, LessonProgress, Review

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """Admin configuration for the Course model"""
    list_display = ('title', 'difficulty', 'duration')
    list_filter = ('difficulty', 'created_at')
    search_fields = ('title', 'description')
    filter_horizontal = ('skills_taught', 'prerequisites')

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    """Admin configuration for the Lesson model"""
    list_display = ('title', 'course', 'order', 'duration')
    list_filter = ('course',)
    search_fields = ('title', 'description')

@admin.register(LearningMaterial)
class LearningMaterialAdmin(admin.ModelAdmin):
    """Admin configuration for the LearningMaterial model"""
    list_display = ('title', 'lesson', 'material_type', 'order')
    list_filter = ('material_type', 'lesson__course')
    search_fields = ('title', 'description', 'content')

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    """Admin configuration for the Enrollment model"""
    list_display = ('user', 'course', 'status', 'progress', 'enrolled_at')
    list_filter = ('status', 'enrolled_at')
    search_fields = ('user__username', 'user__email', 'course__title')

@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    """Admin configuration for the LessonProgress model"""
    list_display = ('enrollment', 'lesson', 'status', 'progress')
    list_filter = ('status', 'started_at')
    search_fields = ('enrollment__user__username', 'enrollment__user__email', 'lesson__title')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Admin configuration for the Review model"""
    list_display = ('user', 'course', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('user__username', 'user__email', 'course__title', 'comment')