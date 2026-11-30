from django.urls import path
from .views import LearnerDetailView, LearnerListCreateView

urlpatterns = [
    path("learners/", LearnerListCreateView.as_view(), name="learner-list-create"),
    path("learners/<uuid:pk>/", LearnerDetailView.as_view(), name="learner-detail"),
]
