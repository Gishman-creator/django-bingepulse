import os
import requests
import random
from datetime import date, datetime

ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@example.com").lower().strip()
ADMIN_NAME = os.environ.get("ADMIN_NAME", "Admin User").strip()
from rest_framework import status, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.authentication import JWTAuthentication
from drf_spectacular.utils import extend_schema, OpenApiParameter


class OptionalJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        try:
            return super().authenticate(request)
        except Exception:
            return None

from .models import (
    User,
    UserSettings,
    MediaItem,
    UserWatchState,
    EpisodeWatchHistory,
    NotificationItem,
)
from .serializers import (
    UserSerializer,
    UserSettingsSerializer,
    MediaItemSerializer,
    NotificationItemSerializer,
    GoogleAuthSerializer,
    LoginSerializer,
    AddUserSerializer,
    AddMediaSerializer,
    ToggleEpisodeSerializer,
    MarkSeasonSerializer,
    TestNotificationSerializer,
)
from .services import search_tmdb, fetch_tmdb_details


class GoogleAuthView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(request=GoogleAuthSerializer, responses={200: dict})
    def post(self, request):
        serializer = GoogleAuthSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"success": False, "message": "Invalid token parameters."}, status=400)

        id_token = serializer.validated_data['idToken']
        try:
            res = requests.get(f"https://oauth2.googleapis.com/tokeninfo?id_token={id_token}", timeout=5)
            if not res.ok:
                return Response({"success": False, "message": "Failed to verify Google Token."}, status=400)

            token_info = res.json()
            email = str(token_info.get("email", "")).lower().strip()
            if not email:
                return Response({"success": False, "message": "No email returned from Google."}, status=400)

            user = User.objects.filter(email=email).first()
            if not user:
                if email == ADMIN_EMAIL:
                    user = User.objects.create_user(email=email, username=email, role="admin")
                    user.set_password("admin123")
                    user.save()
                    UserSettings.objects.get_or_create(user=user, defaults={"email": email, "user_name": ADMIN_NAME})
                else:
                    return Response({
                        "success": False,
                        "message": f'The account "{email}" is not whitelisted. Please contact the administrator.',
                    }, status=403)

            refresh = RefreshToken.for_user(user)
            return Response({
                "success": True,
                "token": str(refresh.access_token),
                "refresh": str(refresh),
                "user": {"email": user.email, "role": user.role},
            })
        except Exception as e:
            return Response({"success": False, "message": f"Google Sign-In error: {str(e)}"}, status=500)


class CredentialsLoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(request=LoginSerializer, responses={200: dict})
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"success": False, "message": "Invalid credentials input."}, status=400)

        email = serializer.validated_data['email'].lower().strip()
        password = serializer.validated_data['password']

        user = User.objects.filter(email=email).first()
        if not user or not user.check_password(password):
            return Response({"success": False, "message": "Invalid email or credentials."}, status=401)

        refresh = RefreshToken.for_user(user)
        return Response({
            "success": True,
            "token": str(refresh.access_token),
            "refresh": str(refresh),
            "user": {"email": user.email, "role": user.role},
        })


class CurrentUserView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(responses={200: dict})
    def get(self, request):
        if request.user and request.user.is_authenticated:
            return Response({"user": {"email": request.user.email, "role": request.user.role}})
        return Response({"user": None})


class LogoutView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(request=None, responses={200: dict})
    def post(self, request):
        return Response({"success": True})


class AdminUserViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def check_admin(self, request):
        return request.user and request.user.role == 'admin'

    @extend_schema(responses={200: UserSerializer(many=True)})
    def list(self, request):
        if not self.check_admin(request):
            return Response({"detail": "Unauthorized. Admin privileges required."}, status=403)
        users = User.objects.all().order_by('-created_at')
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)

    @extend_schema(request=AddUserSerializer, responses={200: dict})
    def create(self, request):
        if not self.check_admin(request):
            return Response({"success": False, "message": "Unauthorized. Admin privileges required."}, status=403)

        serializer = AddUserSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"success": False, "message": "Invalid input."}, status=400)

        email = serializer.validated_data['email'].lower().strip()
        role = serializer.validated_data['role']
        password = serializer.validated_data.get('password') or "password123"

        if User.objects.filter(email=email).exists():
            return Response({"success": False, "message": "User email already whitelisted."}, status=400)

        user = User.objects.create_user(email=email, username=email, role=role)
        user.set_password(password)
        user.save()
        UserSettings.objects.create(user=user, email=email, user_name=email.split('@')[0])

        return Response({"success": True, "message": f'Successfully whitelisted "{email}" as a {role}!'})

    @extend_schema(responses={200: dict})
    def destroy(self, request, pk=None):
        if not self.check_admin(request):
            return Response({"success": False, "message": "Unauthorized. Admin privileges required."}, status=403)

        target = User.objects.filter(pk=pk).first()
        if not target:
            return Response({"success": False, "message": "User not found."}, status=404)

        if target.email == ADMIN_EMAIL:
            return Response({"success": False, "message": "Critical admin account cannot be deleted!"}, status=400)

        email = target.email
        target.delete()
        return Response({"success": True, "message": f'Successfully removed "{email}" from whitelist!'})


class MediaItemViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]
    authentication_classes = [OptionalJWTAuthentication]

    @extend_schema(responses={200: MediaItemSerializer(many=True)})
    def list(self, request):
        items = MediaItem.objects.all().order_by('-created_at')
        serializer = MediaItemSerializer(items, many=True, context={'request': request})
        return Response(serializer.data)

    @extend_schema(responses={200: MediaItemSerializer})
    def retrieve(self, request, pk=None):
        try:
            val = int(pk)
        except (TypeError, ValueError):
            return Response({"detail": "Invalid ID format."}, status=400)

        media_type = request.query_params.get('type', 'tv')

        # 1. Try to find by primary key (Database ID)
        item = MediaItem.objects.filter(pk=val).first()

        # 2. Try to find by TMDb ID
        if not item:
            item = MediaItem.objects.filter(tmdb_id=val, media_type=media_type).first()
        if not item:
            item = MediaItem.objects.filter(tmdb_id=val).first()

        if item:
            serializer = MediaItemSerializer(item, context={'request': request})
            return Response(serializer.data)

        # 3. If untracked, fetch directly from TMDb!
        details = fetch_tmdb_details(val, media_type)
        if not details or not details.get('title'):
            alt_type = 'movie' if media_type == 'tv' else 'tv'
            details = fetch_tmdb_details(val, alt_type)

        if not details or not details.get('title'):
            return Response({"detail": "Media not found in database or TMDb."}, status=404)

        episodes = []
        if details.get('media_type') == 'tv' and details.get('episodes'):
            for ep in details['episodes']:
                episodes.append({
                    'id': 0,
                    'media_id': val,
                    'season_number': ep['season_number'],
                    'episode_number': ep['episode_number'],
                    'air_date': ep.get('air_date'),
                    'name': ep.get('name') or f"Episode {ep['episode_number']}",
                    'overview': ep.get('overview'),
                    'still_path': ep.get('still_path'),
                    'is_watched': False,
                })

        untracked_data = {
            'id': val,
            'tmdb_id': details['tmdb_id'],
            'media_type': details['media_type'],
            'title': details['title'],
            'poster_path': details['poster_path'],
            'backdrop_path': details['backdrop_path'],
            'overview': details['overview'],
            'status': details['status'],
            'next_release_date': details['next_release_date'],
            'genres': details['genres'],
            'runtime': details['runtime'],
            'imdb_rating': details['imdb_rating'],
            'tomatoes_rating': details['tomatoes_rating'],
            'metacritic_rating': details['metacritic_rating'],
            'created_at': '',
            'watch_state': {
                'id': 0,
                'media_id': val,
                'is_movie_watched': False,
                'last_watched_season': 0,
                'last_watched_episode': 0,
                'updated_at': '',
            },
            'episodes': episodes,
            'total_episodes_count': len(episodes),
            'watched_episodes_count': 0,
            'next_unwatched_episode': episodes[0] if episodes else None,
            'is_tracked': False,
        }
        return Response(untracked_data)

    @extend_schema(request=AddMediaSerializer, responses={200: dict})
    def add_media(self, request):
        if not request.user or not request.user.is_authenticated:
            return Response({"success": False, "error": "AUTH_REQUIRED", "message": "Please log in first to perform this action."}, status=401)

        serializer = AddMediaSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"success": False, "message": "Invalid payload."}, status=400)

        tmdb_id = serializer.validated_data['tmdb_id']
        media_type = serializer.validated_data['media_type']

        item = MediaItem.objects.filter(tmdb_id=tmdb_id).first()
        if not item:
            details = fetch_tmdb_details(tmdb_id, media_type)
            if not details:
                return Response({"success": False, "message": "Media details could not be retrieved."}, status=400)

            item = MediaItem.objects.create(
                tmdb_id=details['tmdb_id'],
                media_type=details['media_type'],
                title=details['title'],
                poster_path=details['poster_path'],
                backdrop_path=details['backdrop_path'],
                overview=details['overview'],
                status=details['status'],
                next_release_date=details['next_release_date'],
                genres=details['genres'],
                runtime=details['runtime'],
                imdb_rating=details['imdb_rating'],
                tomatoes_rating=details['tomatoes_rating'],
                metacritic_rating=details['metacritic_rating'],
            )

            if details['media_type'] == 'tv' and details.get('episodes'):
                for ep in details['episodes']:
                    EpisodeWatchHistory.objects.get_or_create(
                        user=request.user,
                        media=item,
                        season_number=ep['season_number'],
                        episode_number=ep['episode_number'],
                        defaults={
                            'air_date': ep.get('air_date'),
                            'name': ep.get('name') or f"Episode {ep['episode_number']}",
                            'overview': ep.get('overview'),
                            'still_path': ep.get('still_path'),
                        }
                    )

        UserWatchState.objects.get_or_create(user=request.user, media=item)

        return Response({"success": True, "message": f'Added "{item.title}" to BingePulse!', "id": item.id})

    @extend_schema(request=None, responses={200: dict})
    def toggle_movie(self, request, pk=None):
        if not request.user or not request.user.is_authenticated:
            return Response({"success": False, "error": "AUTH_REQUIRED", "message": "Please log in first to perform this action."}, status=401)

        media = MediaItem.objects.filter(pk=pk).first()
        if not media:
            return Response({"success": False, "message": "Media not found."}, status=404)

        today_str = date.today()
        if media.next_release_date and media.next_release_date > today_str:
            return Response({
                "success": False,
                "error": "UNRELEASED_MOVIE",
                "message": f'"{media.title}" has not released yet ({media.next_release_date}). You cannot mark unreleased movies as watched.'
            }, status=400)

        state, _ = UserWatchState.objects.get_or_create(user=request.user, media=media)
        state.is_movie_watched = not state.is_movie_watched
        state.save()

        return Response({"success": True, "is_watched": state.is_movie_watched})

    @extend_schema(request=ToggleEpisodeSerializer, responses={200: dict})
    def toggle_episode(self, request, pk=None):
        if not request.user or not request.user.is_authenticated:
            return Response({"success": False, "error": "AUTH_REQUIRED", "message": "Please log in first to perform this action."}, status=401)

        serializer = ToggleEpisodeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"success": False, "message": "season_number and episode_number required."}, status=400)

        season_number = serializer.validated_data['season_number']
        episode_number = serializer.validated_data['episode_number']

        media = MediaItem.objects.filter(pk=pk).first()
        if not media:
            return Response({"success": False, "message": "Media not found."}, status=404)

        ep = EpisodeWatchHistory.objects.filter(user=request.user, media=media, season_number=season_number, episode_number=episode_number).first()
        today_str = date.today()

        if ep and ep.air_date and ep.air_date > today_str and not ep.is_watched:
            return Response({
                "success": False,
                "error": "UNAIRED_EPISODE",
                "message": f"Episode {episode_number} has not aired yet ({ep.air_date}). You cannot mark un-aired episodes as watched."
            }, status=400)

        new_status = not (ep.is_watched if ep else False)
        if ep:
            ep.is_watched = new_status
            ep.save()
        else:
            ep = EpisodeWatchHistory.objects.create(
                user=request.user,
                media=media,
                season_number=season_number,
                episode_number=episode_number,
                is_watched=new_status,
                name=f"Episode {episode_number}"
            )

        if new_status:
            state, _ = UserWatchState.objects.get_or_create(user=request.user, media=media)
            state.last_watched_season = max(state.last_watched_season, season_number)
            state.last_watched_episode = episode_number
            state.save()

        return Response({"success": True, "is_watched": new_status})

    @extend_schema(request=MarkSeasonSerializer, responses={200: dict})
    def mark_season(self, request, pk=None):
        if not request.user or not request.user.is_authenticated:
            return Response({"success": False, "error": "AUTH_REQUIRED", "message": "Please log in first to perform this action."}, status=401)

        serializer = MarkSeasonSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"success": False, "message": "season_number required."}, status=400)

        season_number = serializer.validated_data['season_number']

        media = MediaItem.objects.filter(pk=pk).first()
        if not media:
            return Response({"success": False, "message": "Media not found."}, status=404)

        today_str = date.today()
        eps = EpisodeWatchHistory.objects.filter(user=request.user, media=media, season_number=season_number)

        un_aired_count = eps.filter(air_date__gt=today_str).count()
        aired_eps = eps.filter(air_date__isnull=False, air_date__lte=today_str)
        aired_eps.update(is_watched=True)

        max_ep = aired_eps.order_by('-episode_number').first()
        if max_ep:
            state, _ = UserWatchState.objects.get_or_create(user=request.user, media=media)
            state.last_watched_season = max(state.last_watched_season, season_number)
            state.last_watched_episode = max_ep.episode_number
            state.save()

        if un_aired_count > 0:
            return Response({
                "success": True,
                "warning": True,
                "message": f"Marked all aired episodes in Season {season_number} as watched ({un_aired_count} un-aired episodes skipped)."
            })
        return Response({"success": True, "message": f"Marked Season {season_number} as watched!"})

    @extend_schema(responses={200: dict})
    def destroy(self, request, pk=None):
        if not request.user or not request.user.is_authenticated:
            return Response({"success": False, "error": "AUTH_REQUIRED", "message": "Please log in first to perform this action."}, status=401)

        media = MediaItem.objects.filter(pk=pk).first()
        if not media:
            return Response({"success": False, "message": "Media not found."}, status=404)

        UserWatchState.objects.filter(user=request.user, media=media).delete()
        EpisodeWatchHistory.objects.filter(user=request.user, media=media).delete()

        if not UserWatchState.objects.filter(media=media).exists():
            media.delete()

        return Response({"success": True})

    @extend_schema(request=None, responses={200: dict})
    def seed_demo(self, request):
        if not request.user or not request.user.is_authenticated:
            return Response({"success": False, "error": "AUTH_REQUIRED", "message": "Please log in first to perform this action."}, status=401)

        demo_items = [
            (95479, "tv"),
            (1429, "tv"),
            (95557, "tv"),
            (693134, "movie"),
        ]

        for tmdb_id, media_type in demo_items:
            req_data = {"tmdb_id": tmdb_id, "media_type": media_type}
            serializer = AddMediaSerializer(data=req_data)
            if serializer.is_valid():
                item = MediaItem.objects.filter(tmdb_id=tmdb_id).first()
                if not item:
                    details = fetch_tmdb_details(tmdb_id, media_type)
                    if details:
                        item = MediaItem.objects.create(
                            tmdb_id=details['tmdb_id'],
                            media_type=details['media_type'],
                            title=details['title'],
                            poster_path=details['poster_path'],
                            backdrop_path=details['backdrop_path'],
                            overview=details['overview'],
                            status=details['status'],
                            next_release_date=details['next_release_date'],
                            genres=details['genres'],
                            runtime=details['runtime'],
                            imdb_rating=details['imdb_rating'],
                            tomatoes_rating=details['tomatoes_rating'],
                            metacritic_rating=details['metacritic_rating'],
                        )
                        if details['media_type'] == 'tv' and details.get('episodes'):
                            for ep in details['episodes']:
                                EpisodeWatchHistory.objects.get_or_create(
                                    user=request.user,
                                    media=item,
                                    season_number=ep['season_number'],
                                    episode_number=ep['episode_number'],
                                    defaults={
                                        'air_date': ep.get('air_date'),
                                        'name': ep.get('name') or f"Episode {ep['episode_number']}",
                                        'overview': ep.get('overview'),
                                        'still_path': ep.get('still_path'),
                                    }
                                )
                if item:
                    UserWatchState.objects.get_or_create(user=request.user, media=item)

        return Response({"success": True, "message": "Demo media library successfully populated!"})

    @extend_schema(request=None, responses={200: dict})
    def check_updates(self, request):
        if not request.user or not request.user.is_authenticated:
            return Response({"success": False, "error": "AUTH_REQUIRED", "message": "Please log in to check updates."}, status=401)

        user_states = UserWatchState.objects.filter(user=request.user)
        new_notifications_count = 0
        today_str = date.today()

        for state in user_states:
            item = state.media
            if item.media_type == 'tv':
                details = fetch_tmdb_details(item.tmdb_id, 'tv')
                if not details or not details.get('episodes'):
                    continue

                existing_eps = set(EpisodeWatchHistory.objects.filter(user=request.user, media=item).values_list('season_number', 'episode_number'))
                added_new_season = False
                new_episodes_count = 0

                for ep in details['episodes']:
                    key = (ep['season_number'], ep['episode_number'])
                    if key not in existing_eps:
                        EpisodeWatchHistory.objects.create(
                            user=request.user,
                            media=item,
                            season_number=ep['season_number'],
                            episode_number=ep['episode_number'],
                            air_date=ep.get('air_date'),
                            name=ep.get('name') or f"Episode {ep['episode_number']}",
                            overview=ep.get('overview'),
                            still_path=ep.get('still_path'),
                        )
                        new_episodes_count += 1
                        if not EpisodeWatchHistory.objects.filter(user=request.user, media=item, season_number=ep['season_number']).exclude(episode_number=ep['episode_number']).exists():
                            added_new_season = True
                
                if added_new_season:
                    NotificationItem.objects.create(
                        user=request.user,
                        title=f"New Season for {item.title}",
                        message="A new season has been detected! Season episodes have been added to your tracker.",
                        type="new_season",
                        media=item,
                    )
                    new_notifications_count += 1
                elif new_episodes_count > 0:
                    NotificationItem.objects.create(
                        user=request.user,
                        title=f"New Episodes for {item.title}",
                        message=f"{new_episodes_count} new episode(s) have been added to your tracker.",
                        type="new_season",
                        media=item,
                    )
                    new_notifications_count += 1

            elif item.media_type == 'movie':
                if not state.is_movie_watched:
                    details = fetch_tmdb_details(item.tmdb_id, 'movie')
                    if details and details.get('status') == 'Released':
                        item.status = 'Released'
                        item.save()
                        NotificationItem.objects.create(
                            user=request.user,
                            title=f"Movie Released: {item.title}",
                            message=f'"{item.title}" is now released! It has been moved to your Up Next queue.',
                            type="movie_release",
                            media=item,
                        )
                        new_notifications_count += 1

        return Response({"success": True, "newNotificationsCount": new_notifications_count})


class TmdbSearchView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = [OptionalJWTAuthentication]

    @extend_schema(parameters=[OpenApiParameter("q", str, required=True)], responses={200: dict})
    def get(self, request):
        query = request.query_params.get("q", "")
        results = search_tmdb(query)
        return Response(results)


class NotificationViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: NotificationItemSerializer(many=True)})
    def list(self, request):
        notifications = NotificationItem.objects.filter(user=request.user).order_by('-created_at')
        serializer = NotificationItemSerializer(notifications, many=True)
        return Response(serializer.data)

    @extend_schema(request=None, responses={200: dict})
    def mark_read(self, request, pk=None):
        notif = NotificationItem.objects.filter(user=request.user, pk=pk).first()
        if notif:
            notif.is_read = True
            notif.save()
        return Response({"success": True})

    @extend_schema(request=None, responses={200: dict})
    def mark_all_read(self, request):
        NotificationItem.objects.filter(user=request.user).update(is_read=True)
        return Response({"success": True})

    @extend_schema(responses={200: dict})
    def destroy(self, request, pk=None):
        NotificationItem.objects.filter(user=request.user, pk=pk).delete()
        return Response({"success": True})

    @extend_schema(request=None, responses={200: dict})
    def clear_all(self, request):
        NotificationItem.objects.filter(user=request.user).delete()
        return Response({"success": True})

    @extend_schema(request=TestNotificationSerializer, responses={200: dict})
    def create_test(self, request):
        serializer = TestNotificationSerializer(data=request.data)
        notif_type = "movie"
        if serializer.is_valid():
            notif_type = serializer.validated_data.get("type", "movie")

        if notif_type == "movie":
            NotificationItem.objects.create(
                user=request.user,
                title="Movie Released: Dune: Part Two",
                message='"Dune: Part Two" is now released! It has been moved to your Up Next queue.',
                type="movie_release",
            )
        else:
            NotificationItem.objects.create(
                user=request.user,
                title="New Season for Severance",
                message="Season 2 has been detected! Season episodes have been added to your tracker.",
                type="new_season",
            )
        return Response({"success": True})


class UserSettingsViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: UserSettingsSerializer})
    def get_settings(self, request):
        settings, _ = UserSettings.objects.get_or_create(user=request.user, defaults={"email": request.user.email})
        serializer = UserSettingsSerializer(settings)
        return Response(serializer.data)

    @extend_schema(request=UserSettingsSerializer, responses={200: dict})
    def update_settings(self, request):
        settings, _ = UserSettings.objects.get_or_create(user=request.user, defaults={"email": request.user.email})
        serializer = UserSettingsSerializer(settings, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({"success": True, "settings": serializer.data})
        return Response({"success": False, "message": "Invalid settings input."}, status=400)

    @extend_schema(request=None, responses={200: dict})
    def reset_db(self, request):
        NotificationItem.objects.filter(user=request.user).delete()
        EpisodeWatchHistory.objects.filter(user=request.user).delete()
        UserWatchState.objects.filter(user=request.user).delete()
        return Response({"success": True, "message": "Watch history and tracked media have been reset."})
