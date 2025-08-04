from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CourseViewSet, LessonViewSet, LearningMaterialViewSet,
    EnrollmentViewSet, LessonProgressViewSet, ReviewViewSet
)

router = DefaultRouter()
router.register(r'', CourseViewSet)
router.register(r'lessons', LessonViewSet)
router.register(r'materials', LearningMaterialViewSet)
router.register(r'enrollments', EnrollmentViewSet)
router.register(r'progress', LessonProgressViewSet)
router.register(r'reviews', ReviewViewSet)

urlpatterns = [
    path('', include(router.urls)),
]