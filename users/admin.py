from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User, Skill, UserSkill, CareerGoal, UserPreference

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin configuration for the custom User model"""
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'email', 'bio', 'profile_picture')}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff')
    search_fields = ('username', 'first_name', 'last_name', 'email')

@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    """Admin configuration for the Skill model"""
    list_display = ('name', 'category')
    search_fields = ('name', 'description', 'category')
    list_filter = ('category',)

@admin.register(UserSkill)
class UserSkillAdmin(admin.ModelAdmin):
    """Admin configuration for the UserSkill model"""
    list_display = ('user', 'skill', 'proficiency', 'verified')
    list_filter = ('proficiency', 'verified')
    search_fields = ('user__username', 'user__email', 'skill__name')

@admin.register(CareerGoal)
class CareerGoalAdmin(admin.ModelAdmin):
    """Admin configuration for the CareerGoal model"""
    list_display = ('user', 'title', 'target_date', 'is_achieved')
    list_filter = ('is_achieved', 'target_date')
    search_fields = ('user__username', 'user__email', 'title', 'description')

@admin.register(UserPreference)
class UserPreferenceAdmin(admin.ModelAdmin):
    """Admin configuration for the UserPreference model"""
    list_display = ('user', 'learning_style', 'preferred_difficulty', 'daily_study_time')
    list_filter = ('learning_style', 'preferred_difficulty')
    search_fields = ('user__username', 'user__email', 'interests')