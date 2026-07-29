from django.urls import path
from .views import (
    GoogleAuthView,
    CredentialsLoginView,
    CurrentUserView,
    LogoutView,
    AdminUserViewSet,
    MediaItemViewSet,
    TmdbSearchView,
    NotificationViewSet,
    UserSettingsViewSet,
)

urlpatterns = [
    # Auth Endpoints
    path("auth/google/", GoogleAuthView.as_view(), name="auth-google"),
    path("auth/login/", CredentialsLoginView.as_view(), name="auth-login"),
    path("auth/me/", CurrentUserView.as_view(), name="auth-me"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),

    # Admin Endpoints
    path("admin/users/", AdminUserViewSet.as_view({'get': 'list', 'post': 'create'}), name="admin-users-list"),
    path("admin/users/<int:pk>/", AdminUserViewSet.as_view({'delete': 'destroy'}), name="admin-users-detail"),

    # Media Endpoints
    path("media/", MediaItemViewSet.as_view({'get': 'list'}), name="media-list"),
    path("media/add/", MediaItemViewSet.as_view({'post': 'add_media'}), name="media-add"),
    path("media/seed/", MediaItemViewSet.as_view({'post': 'seed_demo'}), name="media-seed"),
    path("media/check-updates/", MediaItemViewSet.as_view({'post': 'check_updates'}), name="media-check-updates"),
    path("media/<int:pk>/", MediaItemViewSet.as_view({'get': 'retrieve', 'delete': 'destroy'}), name="media-detail"),
    path("media/<int:pk>/toggle-movie/", MediaItemViewSet.as_view({'post': 'toggle_movie'}), name="media-toggle-movie"),
    path("media/<int:pk>/toggle-episode/", MediaItemViewSet.as_view({'post': 'toggle_episode'}), name="media-toggle-episode"),
    path("media/<int:pk>/mark-season/", MediaItemViewSet.as_view({'post': 'mark_season'}), name="media-mark-season"),

    # TMDb Search Endpoint
    path("tmdb/search/", TmdbSearchView.as_view(), name="tmdb-search"),

    # Notifications Endpoints
    path("notifications/", NotificationViewSet.as_view({'get': 'list'}), name="notifications-list"),
    path("notifications/mark-all-read/", NotificationViewSet.as_view({'post': 'mark_all_read'}), name="notifications-mark-all-read"),
    path("notifications/clear-all/", NotificationViewSet.as_view({'delete': 'clear_all'}), name="notifications-clear-all"),
    path("notifications/test/", NotificationViewSet.as_view({'post': 'create_test'}), name="notifications-create-test"),
    path("notifications/<int:pk>/read/", NotificationViewSet.as_view({'post': 'mark_read'}), name="notifications-mark-read"),
    path("notifications/<int:pk>/", NotificationViewSet.as_view({'delete': 'destroy'}), name="notifications-detail"),

    # User Settings Endpoints
    path("settings/", UserSettingsViewSet.as_view({'get': 'get_settings', 'post': 'update_settings'}), name="user-settings"),
    path("settings/reset-db/", UserSettingsViewSet.as_view({'post': 'reset_db'}), name="user-settings-reset-db"),
]
