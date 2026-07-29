from rest_framework import serializers
from datetime import date
from drf_spectacular.utils import extend_schema_field
from .models import (
    User,
    UserSettings,
    MediaItem,
    UserWatchState,
    EpisodeWatchHistory,
    NotificationItem,
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'role', 'created_at']


class UserSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSettings
        fields = [
            'id',
            'user_name',
            'email',
            'notify_email',
            'notify_browser',
            'notify_on_release_day',
            'notify_days_before',
            'default_view',
        ]


class EpisodeWatchHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = EpisodeWatchHistory
        fields = [
            'id',
            'media',
            'season_number',
            'episode_number',
            'is_watched',
            'air_date',
            'name',
            'overview',
            'still_path',
        ]


class UserWatchStateSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserWatchState
        fields = [
            'id',
            'media',
            'is_movie_watched',
            'last_watched_season',
            'last_watched_episode',
            'updated_at',
        ]


class MediaItemSerializer(serializers.ModelSerializer):
    watch_state = serializers.SerializerMethodField()
    episodes = serializers.SerializerMethodField()
    total_episodes_count = serializers.SerializerMethodField()
    watched_episodes_count = serializers.SerializerMethodField()
    next_unwatched_episode = serializers.SerializerMethodField()
    is_tracked = serializers.SerializerMethodField()

    class Meta:
        model = MediaItem
        fields = [
            'id',
            'tmdb_id',
            'media_type',
            'title',
            'poster_path',
            'backdrop_path',
            'overview',
            'status',
            'next_release_date',
            'genres',
            'runtime',
            'imdb_rating',
            'tomatoes_rating',
            'metacritic_rating',
            'created_at',
            'watch_state',
            'episodes',
            'total_episodes_count',
            'watched_episodes_count',
            'next_unwatched_episode',
            'is_tracked',
        ]

    @extend_schema_field(serializers.BooleanField())
    def get_is_tracked(self, obj):
        user = self.get_user()
        if not user:
            return True
        return UserWatchState.objects.filter(user=user, media=obj).exists()

    def get_user(self):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return request.user
        return None

    @extend_schema_field(UserWatchStateSerializer(allow_null=True))
    def get_watch_state(self, obj):
        user = self.get_user()
        if not user:
            return None
        state = UserWatchState.objects.filter(user=user, media=obj).first()
        if state:
            return UserWatchStateSerializer(state).data
        return None

    @extend_schema_field(EpisodeWatchHistorySerializer(many=True))
    def get_episodes(self, obj):
        user = self.get_user()
        if not user:
            return []
        eps = EpisodeWatchHistory.objects.filter(user=user, media=obj).order_by('season_number', 'episode_number')
        return EpisodeWatchHistorySerializer(eps, many=True).data

    @extend_schema_field(serializers.IntegerField())
    def get_total_episodes_count(self, obj):
        user = self.get_user()
        if not user:
            return 0
        return EpisodeWatchHistory.objects.filter(user=user, media=obj).count()

    @extend_schema_field(serializers.IntegerField())
    def get_watched_episodes_count(self, obj):
        user = self.get_user()
        if not user:
            return 0
        return EpisodeWatchHistory.objects.filter(user=user, media=obj, is_watched=True).count()

    @extend_schema_field(EpisodeWatchHistorySerializer(allow_null=True))
    def get_next_unwatched_episode(self, obj):
        user = self.get_user()
        if not user:
            return None
        today_str = date.today()
        ep = EpisodeWatchHistory.objects.filter(
            user=user, media=obj, is_watched=False, air_date__isnull=False, air_date__lte=today_str
        ).order_by('season_number', 'episode_number').first()
        if ep:
            return EpisodeWatchHistorySerializer(ep).data
        return None


class NotificationItemSerializer(serializers.ModelSerializer):
    media_id = serializers.SerializerMethodField()

    class Meta:
        model = NotificationItem
        fields = ['id', 'title', 'message', 'type', 'media_id', 'is_read', 'created_at']

    @extend_schema_field(serializers.IntegerField(allow_null=True))
    def get_media_id(self, obj):
        return obj.media.id if obj.media else None


class GoogleAuthSerializer(serializers.Serializer):
    idToken = serializers.CharField(required=True)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True)


class AddUserSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    role = serializers.ChoiceField(choices=['admin', 'user'], default='user')
    password = serializers.CharField(required=False, allow_blank=True)


class AddMediaSerializer(serializers.Serializer):
    tmdb_id = serializers.IntegerField(required=True)
    media_type = serializers.ChoiceField(choices=['movie', 'tv'], required=True)


class ToggleEpisodeSerializer(serializers.Serializer):
    season_number = serializers.IntegerField(required=True)
    episode_number = serializers.IntegerField(required=True)


class MarkSeasonSerializer(serializers.Serializer):
    season_number = serializers.IntegerField(required=True)


class TestNotificationSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=['movie', 'tv'], default='movie')
