import os
import requests
import re
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p"
MDBLIST_BASE_URL = "https://mdblist.com/api"
TVMAZE_BASE_URL = "https://api.tvmaze.com"


def get_image_url(path, size="w500"):
    if not path:
        return "https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=800&auto=format&fit=crop&q=60"
    if str(path).startswith("http"):
        return path
    return f"{TMDB_IMAGE_BASE}/{size}{path}"


def fetch_mdblist_ratings(tmdb_id):
    api_key = os.environ.get("MDBLIST_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        url = f"{MDBLIST_BASE_URL}/?apikey={api_key}&tmdb={tmdb_id}"
        resp = requests.get(url, headers={"accept": "application/json"}, timeout=3)
        if resp.status_code == 200:
            data = resp.json()
            ratings = {}
            if isinstance(data.get("ratings"), list):
                for r in data["ratings"]:
                    source = str(r.get("source", "")).lower()
                    if "imdb" in source and r.get("value"):
                        ratings["imdb"] = str(r["value"])
                    if "tomatoes" in source and r.get("value"):
                        ratings["tomatoes"] = str(r["value"])
                    if "metacritic" in source and r.get("value"):
                        ratings["metacritic"] = str(r["value"])
                    if "trakt" in source and r.get("value"):
                        ratings["trakt"] = str(r["value"])
            if data.get("imdb_rating") and "imdb" not in ratings:
                ratings["imdb"] = str(data["imdb_rating"])
            return ratings if ratings else None
    except Exception as e:
        print(f"MDBList fetch warning: {e}")
    return None


def fetch_tvmaze_episodes(title, imdb_id=None):
    api_key = os.environ.get("TVMAZE_API_KEY", "").strip()
    api_key_param = f"&apikey={api_key}" if api_key else ""
    show_id = None

    try:
        if imdb_id and str(imdb_id).startswith("tt"):
            try:
                lookup_url = f"{TVMAZE_BASE_URL}/lookup/shows?imdb={imdb_id}{api_key_param}"
                lookup_resp = requests.get(lookup_url, timeout=3)
                if lookup_resp.status_code == 200:
                    lookup_data = lookup_resp.json()
                    if lookup_data.get("id"):
                        show_id = lookup_data["id"]
            except Exception:
                pass

        if not show_id:
            search_url = f"{TVMAZE_BASE_URL}/singlesearch/shows?q={requests.utils.quote(title)}&embed=episodes{api_key_param}"
            search_resp = requests.get(search_url, timeout=3)
            if search_resp.status_code == 200:
                search_data = search_resp.json()
                raw_eps = search_data.get("_embedded", {}).get("episodes", [])
                if raw_eps:
                    return map_tvmaze_episodes(raw_eps)
                if search_data.get("id"):
                    show_id = search_data["id"]

        if show_id:
            ep_url = f"{TVMAZE_BASE_URL}/shows/{show_id}/episodes?{api_key_param.lstrip('&')}"
            ep_resp = requests.get(ep_url, timeout=3)
            if ep_resp.status_code == 200:
                raw_eps = ep_resp.json()
                if isinstance(raw_eps, list) and raw_eps:
                    return map_tvmaze_episodes(raw_eps)
    except Exception as e:
        print(f"TVMaze fetch warning: {e}")
    return None


def map_tvmaze_episodes(raw_eps):
    result = []
    for ep in raw_eps:
        if ep.get("season", 0) > 0 and ep.get("number", 0) > 0:
            summary = ep.get("summary", "") or ""
            clean_summary = re.sub(r"<[^>]*>", "", summary).strip()
            image = ep.get("image") or {}
            still_path = image.get("original") or image.get("medium") or None
            result.append({
                "season_number": int(ep["season"]),
                "episode_number": int(ep["number"]),
                "name": str(ep.get("name") or f"Episode {ep['number']}"),
                "overview": clean_summary,
                "still_path": still_path,
                "air_date": ep.get("airdate") or None,
            })
    return result


def search_tmdb(query):
    api_key = os.environ.get("TMDB_API_KEY", "").strip()
    if not query or not query.strip():
        return []

    if api_key:
        try:
            is_token = len(api_key) > 50
            if is_token:
                url = f"{TMDB_BASE_URL}/search/multi?query={requests.utils.quote(query)}&include_adult=false"
                headers = {"accept": "application/json", "Authorization": f"Bearer {api_key}"}
            else:
                url = f"{TMDB_BASE_URL}/search/multi?api_key={api_key}&query={requests.utils.quote(query)}&include_adult=false"
                headers = {"accept": "application/json"}

            resp = requests.get(url, headers=headers, timeout=3)
            if resp.status_code == 200:
                data = resp.json()
                results = []
                for item in data.get("results", []):
                    media_type = item.get("media_type")
                    if media_type in ["movie", "tv"]:
                        results.append({
                            "id": item.get("id"),
                            "title": item.get("title") or item.get("name"),
                            "media_type": media_type,
                            "poster_path": get_image_url(item.get("poster_path")),
                            "backdrop_path": get_image_url(item.get("backdrop_path"), "original"),
                            "overview": item.get("overview") or "No overview available.",
                            "release_date": item.get("release_date") or item.get("first_air_date"),
                            "vote_average": item.get("vote_average"),
                        })
                return results
        except Exception as e:
            print(f"TMDb search error: {e}")

    return []


def _fetch_single_season(tmdb_id, season_num, is_token, api_key, backdrop_url=None):
    headers = {"accept": "application/json"}
    if is_token:
        headers["Authorization"] = f"Bearer {api_key}"
        s_url = f"{TMDB_BASE_URL}/tv/{tmdb_id}/season/{season_num}"
    else:
        s_url = f"{TMDB_BASE_URL}/tv/{tmdb_id}/season/{season_num}?api_key={api_key}"

    try:
        s_resp = requests.get(s_url, headers=headers, timeout=3)
        if s_resp.status_code == 200:
            s_data = s_resp.json()
            eps = []
            for ep in s_data.get("episodes", []):
                still_p = get_image_url(ep.get("still_path")) if ep.get("still_path") else backdrop_url
                eps.append({
                    "season_number": ep.get("season_number", season_num),
                    "episode_number": ep.get("episode_number"),
                    "air_date": ep.get("air_date") or "2024-01-01",
                    "name": ep.get("name") or f"Episode {ep.get('episode_number')}",
                    "overview": ep.get("overview") or "",
                    "still_path": still_p,
                })
            return season_num, eps
    except Exception as e:
        print(f"Error fetching TMDb season {season_num}: {e}")
    return season_num, []


def fetch_tmdb_details(tmdb_id, media_type):
    api_key = os.environ.get("TMDB_API_KEY", "").strip()
    data = None
    title_name = ""
    imdb_id = None

    if api_key:
        try:
            is_token = len(api_key) > 50
            if is_token:
                url = f"{TMDB_BASE_URL}/{media_type}/{tmdb_id}?append_to_response=next_episode_to_air,external_ids"
                headers = {"accept": "application/json", "Authorization": f"Bearer {api_key}"}
            else:
                url = f"{TMDB_BASE_URL}/{media_type}/{tmdb_id}?api_key={api_key}&append_to_response=next_episode_to_air,external_ids"
                headers = {"accept": "application/json"}

            resp = requests.get(url, headers=headers, timeout=3)
            if resp.status_code == 200:
                data = resp.json()
                title_name = data.get("title") or data.get("name") or ""
                imdb_id = data.get("external_ids", {}).get("imdb_id")
        except Exception as e:
            print(f"TMDb details fetch error: {e}")

    episodes = []
    if media_type == "tv" and data and data.get("seasons"):
        is_token = len(api_key) > 50
        backdrop_url = get_image_url(data.get("backdrop_path"), "original") if data.get("backdrop_path") else None
        
        valid_seasons = [s["season_number"] for s in data.get("seasons", []) if s.get("season_number", 0) > 0]
        
        # Parallelize season fetching using ThreadPoolExecutor for sub-second speeds
        tmdb_eps_by_season = {}
        with ThreadPoolExecutor(max_workers=min(len(valid_seasons) or 1, 8)) as executor:
            futures = [
                executor.submit(_fetch_single_season, tmdb_id, s_num, is_token, api_key, backdrop_url)
                for s_num in valid_seasons
            ]
            for future in futures:
                s_num, eps = future.result()
                if eps:
                    tmdb_eps_by_season[s_num] = eps

        # Maintain season order
        tmdb_eps = []
        for s_num in sorted(tmdb_eps_by_season.keys()):
            tmdb_eps.extend(tmdb_eps_by_season[s_num])

        # Try TVMaze episodes to arrange TMDb episodes into TVMaze seasons
        try:
            tvmaze_eps = fetch_tvmaze_episodes(title_name or f"Show #{tmdb_id}", imdb_id)
            if tvmaze_eps:
                sorted_tmdb = sorted(tmdb_eps, key=lambda x: (x["season_number"], x["episode_number"]))
                sorted_tvmaze = sorted(tvmaze_eps, key=lambda x: (x["season_number"], x["episode_number"]))
                tvmaze_map = {f"{ep['season_number']}-{ep['episode_number']}": ep for ep in sorted_tvmaze}

                mapped_eps = []
                for idx, tm_ep in enumerate(sorted_tmdb):
                    s_e_key = f"{tm_ep['season_number']}-{tm_ep['episode_number']}"
                    tv_ep = tvmaze_map.get(s_e_key) or (sorted_tvmaze[idx] if idx < len(sorted_tvmaze) else None)

                    mapped_eps.append({
                        "season_number": tv_ep["season_number"] if tv_ep else tm_ep["season_number"],
                        "episode_number": tv_ep["episode_number"] if tv_ep else tm_ep["episode_number"],
                        "air_date": (tv_ep.get("air_date") if tv_ep and tv_ep.get("air_date") else tm_ep.get("air_date")) or "2024-01-01",
                        "name": tm_ep.get("name") or (tv_ep.get("name") if tv_ep else None) or f"Episode {tm_ep['episode_number']}",
                        "overview": tm_ep.get("overview") or (tv_ep.get("overview") if tv_ep else "") or "",
                        "still_path": tm_ep.get("still_path") or (tv_ep.get("still_path") if tv_ep else None) or backdrop_url,
                    })

                mapped_eps.sort(key=lambda x: (x["season_number"], x["episode_number"]))
                episodes = mapped_eps
            else:
                episodes = tmdb_eps
        except Exception as e:
            print(f"TVMaze episode arrangement warning: {e}")
            episodes = tmdb_eps

    mdblist_ratings = fetch_mdblist_ratings(tmdb_id)

    if data:
        genres_list = ", ".join([g["name"] for g in data.get("genres", []) if "name" in g]) if data.get("genres") else None
        runtime_str = None
        if media_type == "movie" and data.get("runtime"):
            hrs = data["runtime"] // 60
            mins = data["runtime"] % 60
            runtime_str = f"{hrs}h {mins}m" if hrs > 0 else f"{mins}m"
        elif media_type == "tv" and data.get("episode_run_time"):
            runtime_str = f"{data['episode_run_time'][0]}m / ep"

        next_air = data.get("next_episode_to_air", {}).get("air_date") if data.get("next_episode_to_air") else None

        return {
            "tmdb_id": data.get("id"),
            "media_type": media_type,
            "title": data.get("title") or data.get("name"),
            "poster_path": get_image_url(data.get("poster_path")),
            "backdrop_path": get_image_url(data.get("backdrop_path"), "original"),
            "overview": data.get("overview") or "",
            "status": data.get("status") or ("Released" if media_type == "movie" else "Returning Series"),
            "next_release_date": next_air or data.get("release_date") or None,
            "genres": genres_list,
            "runtime": runtime_str,
            "imdb_rating": mdblist_ratings.get("imdb") if mdblist_ratings and mdblist_ratings.get("imdb") else (f"{data.get('vote_average'):.1f}/10" if data.get("vote_average") else None),
            "tomatoes_rating": mdblist_ratings.get("tomatoes") if mdblist_ratings else None,
            "metacritic_rating": mdblist_ratings.get("metacritic") if mdblist_ratings else None,
            "episodes": episodes,
        }

    return None
