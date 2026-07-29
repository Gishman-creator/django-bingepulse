import os
from django.db import models
from django.contrib.auth.models import AbstractUser


def get_default_admin_name():
    return os.environ.get("ADMIN_NAME", "Admin User").strip()


def get_default_admin_email():
    return os.environ.get("ADMIN_EMAIL", "admin@example.com").lower().strip()


class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('user', 'User'),
    )
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def save(self, *args, **kwargs):
        if not self.username:
            self.username = self.email
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.email} ({self.role})"


class UserSettings(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='settings')
    user_name = models.CharField(max_length=255, default=get_default_admin_name)
    email = models.EmailField(default=get_default_admin_email)
    notify_email = models.BooleanField(default=True)
    notify_browser = models.BooleanField(default=True)
    notify_on_release_day = models.BooleanField(default=True)
    notify_days_before = models.IntegerField(default=1)
    default_view = models.CharField(max_length=20, default='grid')

    def __str__(self):
        return f"Settings for {self.user.email}"


class MediaItem(models.Model):
    MEDIA_TYPE_CHOICES = (
        ('movie', 'Movie'),
        ('tv', 'TV Show'),
    )
    tmdb_id = models.IntegerField(unique=True)
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPE_CHOICES)
    title = models.CharField(max_length=500)
    poster_path = models.CharField(max_length=500, null=True, blank=True)
    backdrop_path = models.CharField(max_length=500, null=True, blank=True)
    overview = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=100, null=True, blank=True)
    next_release_date = models.DateField(null=True, blank=True)
    genres = models.CharField(max_length=500, null=True, blank=True)
    runtime = models.CharField(max_length=100, null=True, blank=True)
    imdb_rating = models.CharField(max_length=50, null=True, blank=True)
    tomatoes_rating = models.CharField(max_length=50, null=True, blank=True)
    metacritic_rating = models.CharField(max_length=50, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.media_type})"


class UserWatchState(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='watch_states')
    media = models.ForeignKey(MediaItem, on_delete=models.CASCADE, related_name='watch_states')
    is_movie_watched = models.BooleanField(default=False)
    last_watched_season = models.IntegerField(default=0)
    last_watched_episode = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'media')

    def __str__(self):
        return f"Watch state for {self.user.email} - {self.media.title}"


class EpisodeWatchHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='episode_history')
    media = models.ForeignKey(MediaItem, on_delete=models.CASCADE, related_name='episodes')
    season_number = models.IntegerField()
    episode_number = models.IntegerField()
    is_watched = models.BooleanField(default=False)
    air_date = models.DateField(null=True, blank=True)
    name = models.CharField(max_length=500, null=True, blank=True)
    overview = models.TextField(null=True, blank=True)
    still_path = models.CharField(max_length=500, null=True, blank=True)

    class Meta:
        unique_together = ('user', 'media', 'season_number', 'episode_number')

    def __str__(self):
        return f"{self.media.title} S{self.season_number}E{self.episode_number}"


class NotificationItem(models.Model):
    TYPE_CHOICES = (
        ('new_season', 'New Season'),
        ('episode_air', 'Episode Air'),
        ('movie_release', 'Movie Release'),
        ('general', 'General'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    type = models.CharField(max_length=50, choices=TYPE_CHOICES, default='general')
    media = models.ForeignKey(MediaItem, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.type}] {self.title} ({self.user.email})"
