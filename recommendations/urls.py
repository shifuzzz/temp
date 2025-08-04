from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    LearningPathViewSet, PathItemViewSet, RecommendationViewSet,
    UserFeedbackViewSet, CareerPathViewSet
)

router = DefaultRouter()
router.register(r'learning-paths', LearningPathViewSet)
router.register(r'path-items', PathItemViewSet)
router.register(r'recommendations', RecommendationViewSet)
router.register(r'feedback', UserFeedbackViewSet)
router.register(r'career-paths', CareerPathViewSet)

urlpatterns = [
    path('', include(router.urls)),
]