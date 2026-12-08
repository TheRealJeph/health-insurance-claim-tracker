
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    RegisterView,
    LoginView,
    MeView,
    LogoutView,
    FacilityViewSet,
    ClaimViewSet,
    NotificationList,
    NotificationReadView,
    Overview,
    DocumentDownloadView,
    DocumentDeleteView,
    OfficerRegistrationListView,
    OfficerRegistrationDecisionView,
)
router = DefaultRouter()

router.register(
    "facilities",
    FacilityViewSet,
    basename="facilities",
)

router.register(
    "claims",
    ClaimViewSet,
    basename="claims",
)

urlpatterns = [
    # Authentication
    path("auth/register/", RegisterView.as_view()),
    path("auth/login/", LoginView.as_view()),
    path("auth/me/", MeView.as_view()),
    path("auth/logout/", LogoutView.as_view()),

    # Notifications
    path("notifications/", NotificationList.as_view()),
    path(
        "notifications/<int:pk>/read/",
        NotificationReadView.as_view(),
    ),

    # Analytics
    path("analytics/overview/", Overview.as_view()),

    # Administrator: officer registration management
    path(
        "admin/officer-registrations/",
        OfficerRegistrationListView.as_view(),
    ),
    path(
        "admin/officer-registrations/<int:pk>/<str:decision>/",
        OfficerRegistrationDecisionView.as_view(),
    ),
    # API routes
    path("", include(router.urls)),
    path(
    "documents/<int:pk>/download/",
    DocumentDownloadView.as_view(),
    name="document-download",
),
path(
    "documents/<int:pk>/",
    DocumentDeleteView.as_view(),
    name="document-delete",
),
]
