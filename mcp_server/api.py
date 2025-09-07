import sys
import os
import requests
import json
from typing import Optional, Dict, Any, List

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from auth import get_access_token

STRAVA_BASE_URL = "https://www.strava.com/api/v3"

def create_activity(name: str, sport_type: str, start_date_local: str, elapsed_time: int, 
                   type: Optional[str] = None, description: Optional[str] = None, 
                   distance: Optional[float] = None, trainer: Optional[bool] = None, 
                   commute: Optional[bool] = None):
    
    token = get_access_token()
    data = {
        "name": name,
        "sport_type": sport_type,
        "start_date_local": start_date_local,
        "elapsed_time": elapsed_time
    }
    if type:
        data["type"] = type
    if description:
        data["description"] = description
    if distance:
        data["distance"] = distance
    if trainer is not None:
        data["trainer"] = 1 if trainer else 0
    if commute is not None:
        data["commute"] = 1 if commute else 0
        
    res = requests.post(f"{STRAVA_BASE_URL}/activities", json=data,
                       headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_activity_by_id(activity_id: int):
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/activities/{activity_id}", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_activity_comments(activity_id: int, page: int = 1, per_page: int = 30):
    
    token = get_access_token()
    params = {"page": page, "per_page": per_page}
    res = requests.get(f"{STRAVA_BASE_URL}/activities/{activity_id}/comments", 
                      params=params,
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_activity_kudoers(activity_id: int, page: int = 1, per_page: int = 30):
    
    token = get_access_token()
    params = {"page": page, "per_page": per_page}
    res = requests.get(f"{STRAVA_BASE_URL}/activities/{activity_id}/kudos", 
                      params=params,
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_activity_laps(activity_id: int):
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/activities/{activity_id}/laps", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_latest_activities(before: Optional[int] = None, after: Optional[int] = None,
                         page: int = 1, per_page: int = 30):
    
    token = get_access_token()
    params = {"page": page, "per_page": per_page}
    if before:
        params["before"] = before
    if after:
        params["after"] = after
        
    res = requests.get(f"{STRAVA_BASE_URL}/athlete/activities", 
                      params=params,
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_activity_zones(activity_id: int):
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/activities/{activity_id}/zones", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def update_activity(activity_id: int, **kwargs):
    
    token = get_access_token()
    res = requests.put(f"{STRAVA_BASE_URL}/activities/{activity_id}", json=kwargs,
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_authenticated_athlete():
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/athlete", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_athlete_zones():
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/athlete/zones", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_athlete_stats(athlete_id: int):
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/athletes/{athlete_id}/stats", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def update_athlete(city: Optional[str] = None, state: Optional[str] = None,
                  country: Optional[str] = None, sex: Optional[str] = None,
                  weight: Optional[float] = None):
    
    token = get_access_token()
    data = {}
    if city:
        data["city"] = city
    if state:
        data["state"] = state
    if country:
        data["country"] = country
    if sex:
        data["sex"] = sex
    if weight:
        data["weight"] = weight
    
    res = requests.put(f"{STRAVA_BASE_URL}/athlete", json=data,
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_club_by_id(club_id: int):
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/clubs/{club_id}", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_club_activities(club_id: int, page: Optional[int] = None, per_page: Optional[int] = None):
    
    token = get_access_token()
    params = {}
    if page:
        params["page"] = page
    if per_page:
        params["per_page"] = per_page
    
    res = requests.get(f"{STRAVA_BASE_URL}/clubs/{club_id}/activities", 
                      params=params, headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_club_administrators(club_id: int, page: Optional[int] = None, per_page: Optional[int] = None):
    
    token = get_access_token()
    params = {}
    if page:
        params["page"] = page
    if per_page:
        params["per_page"] = per_page
    
    res = requests.get(f"{STRAVA_BASE_URL}/clubs/{club_id}/admins", 
                      params=params, headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_club_members(club_id: int, page: Optional[int] = None, per_page: Optional[int] = None):
    
    token = get_access_token()
    params = {}
    if page:
        params["page"] = page
    if per_page:
        params["per_page"] = per_page
    
    res = requests.get(f"{STRAVA_BASE_URL}/clubs/{club_id}/members", 
                      params=params, headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_athlete_clubs(page: Optional[int] = None, per_page: Optional[int] = None):
    
    token = get_access_token()
    params = {}
    if page:
        params["page"] = page
    if per_page:
        params["per_page"] = per_page
    
    res = requests.get(f"{STRAVA_BASE_URL}/athlete/clubs", 
                      params=params, headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_gear_by_id(gear_id: str):
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/gear/{gear_id}", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_route_gpx(route_id: int):
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/routes/{route_id}/export_gpx", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.text

def get_route_tcx(route_id: int):
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/routes/{route_id}/export_tcx", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.text

def get_route_by_id(route_id: int):
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/routes/{route_id}", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_athlete_routes(page: int = 1, per_page: int = 30):
    
    token = get_access_token()
    params = {"page": page, "per_page": per_page}
    res = requests.get(f"{STRAVA_BASE_URL}/athlete/routes", 
                      params=params,
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_segment_efforts(segment_id: int, start_date_local: Optional[str] = None,
                       end_date_local: Optional[str] = None, per_page: Optional[int] = None):
    
    token = get_access_token()
    params = {"segment_id": segment_id}
    if start_date_local:
        params["start_date_local"] = start_date_local
    if end_date_local:
        params["end_date_local"] = end_date_local
    if per_page:
        params["per_page"] = per_page
    
    res = requests.get(f"{STRAVA_BASE_URL}/segment_efforts", 
                      params=params, headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_segment_effort_by_id(effort_id: int):
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/segment_efforts/{effort_id}", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def explore_segments(bounds: List[float], activity_type: Optional[str] = None,
                    min_cat: Optional[int] = None, max_cat: Optional[int] = None):
    
    token = get_access_token()
    params = {"bounds": ",".join(map(str, bounds))}
    if activity_type:
        params["activity_type"] = activity_type
    if min_cat is not None:
        params["min_cat"] = min_cat
    if max_cat is not None:
        params["max_cat"] = max_cat
    
    res = requests.get(f"{STRAVA_BASE_URL}/segments/explore", 
                      params=params, headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_segment_by_id(segment_id: int):
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/segments/{segment_id}", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_starred_segments(page: int = 1, per_page: int = 30):
    
    token = get_access_token()
    params = {"page": page, "per_page": per_page}
    res = requests.get(f"{STRAVA_BASE_URL}/segments/starred", 
                      params=params,
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def star_segment(segment_id: int, starred: bool = True):
    
    token = get_access_token()
    data = {"starred": starred}
    res = requests.put(f"{STRAVA_BASE_URL}/segments/{segment_id}/starred", json=data,
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_activity_streams(activity_id: int, keys: List[str], key_by_type: bool = True):
    
    token = get_access_token()
    keys_str = ",".join(keys)
    params = {"keys": keys_str, "key_by_type": key_by_type}
    res = requests.get(f"{STRAVA_BASE_URL}/activities/{activity_id}/streams", 
                      params=params,
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_segment_effort_streams(effort_id: int, keys: List[str], key_by_type: bool = True):
    
    token = get_access_token()
    keys_str = ",".join(keys)
    params = {"keys": keys_str, "key_by_type": key_by_type}
    res = requests.get(f"{STRAVA_BASE_URL}/segment_efforts/{effort_id}/streams", 
                      params=params,
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_segment_streams(segment_id: int, keys: List[str], key_by_type: bool = True):
    
    token = get_access_token()
    keys_str = ",".join(keys)
    params = {"keys": keys_str, "key_by_type": key_by_type}
    res = requests.get(f"{STRAVA_BASE_URL}/segments/{segment_id}/streams", 
                      params=params,
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def get_route_streams(route_id: int, keys: List[str], key_by_type: bool = True):
    
    token = get_access_token()
    keys_str = ",".join(keys)
    params = {"keys": keys_str, "key_by_type": key_by_type}
    res = requests.get(f"{STRAVA_BASE_URL}/routes/{route_id}/streams", 
                      params=params,
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()

def create_upload(file_path: str, name: Optional[str] = None, description: Optional[str] = None,
                 trainer: Optional[bool] = None, commute: Optional[bool] = None,
                 data_type: Optional[str] = None, external_id: Optional[str] = None):
    
    token = get_access_token()
    
    with open(file_path, 'rb') as f:
        files = {'file': f}
        data = {}
        if name:
            data['name'] = name
        if description:
            data['description'] = description
        if trainer is not None:
            data['trainer'] = str(trainer).lower()
        if commute is not None:
            data['commute'] = str(commute).lower()
        if data_type:
            data['data_type'] = data_type
        if external_id:
            data['external_id'] = external_id
        
        res = requests.post(f"{STRAVA_BASE_URL}/uploads", files=files, data=data,
                           headers={"Authorization": f"Bearer {token}"})
        res.raise_for_status()
        return res.json()

def get_upload_by_id(upload_id: int):
    
    token = get_access_token()
    res = requests.get(f"{STRAVA_BASE_URL}/uploads/{upload_id}", 
                      headers={"Authorization": f"Bearer {token}"})
    res.raise_for_status()
    return res.json()