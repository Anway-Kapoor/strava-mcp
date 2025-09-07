import sys
import os
from mcp.server.fastmcp import FastMCP
from typing import Optional, List

print("Starting server.py...", file=sys.stderr)

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

try:
    from api import (
        create_activity, get_activity_by_id, get_activity_comments, get_activity_kudoers,
        get_activity_laps, get_latest_activities, get_activity_zones, update_activity,
        get_authenticated_athlete, get_athlete_zones, get_athlete_stats, update_athlete,
        get_club_activities, get_club_administrators, get_club_by_id, get_club_members, get_athlete_clubs,
        get_gear_by_id,
        get_route_gpx, get_route_tcx, get_route_by_id, get_athlete_routes,
        get_segment_efforts, get_segment_effort_by_id,
        explore_segments, get_starred_segments, get_segment_by_id, star_segment,
        get_activity_streams, get_route_streams, get_segment_effort_streams, get_segment_streams,
        create_upload, get_upload_by_id
    )
    print("Successfully imported all API functions", file=sys.stderr)
except Exception as e:
    print(f"Failed to import API functions: {e}", file=sys.stderr)
    raise
    
mcp = FastMCP("strava-mcp")
print("Created FastMCP instance", file=sys.stderr)

@mcp.tool()
def create_strava_activity(name: str, sport_type: str, start_date_local: str, elapsed_time: int, 
                          type: Optional[str] = None, description: Optional[str] = None, 
                          distance: Optional[float] = None, trainer: Optional[bool] = None, 
                          commute: Optional[bool] = None):
    
    try:
        return create_activity(name, sport_type, start_date_local, elapsed_time, 
                             type, description, distance, trainer, commute)
    except Exception as e:
        print(f"Error in create_strava_activity: {e}", file=sys.stderr)
        raise

@mcp.tool()
def update_strava_activity(activity_id: int, name: Optional[str] = None, description: Optional[str] = None,
                          type: Optional[str] = None, sport_type: Optional[str] = None,
                          commute: Optional[bool] = None, trainer: Optional[bool] = None,
                          hide_from_home: Optional[bool] = None, gear_id: Optional[str] = None):
    
    try:
        kwargs = {}
        if name is not None:
            kwargs['name'] = name
        if description is not None:
            kwargs['description'] = description
        if type is not None:
            kwargs['type'] = type
        if sport_type is not None:
            kwargs['sport_type'] = sport_type
        if commute is not None:
            kwargs['commute'] = commute
        if trainer is not None:
            kwargs['trainer'] = trainer
        if hide_from_home is not None:
            kwargs['hide_from_home'] = hide_from_home
        if gear_id is not None:
            kwargs['gear_id'] = gear_id
        return update_activity(activity_id, **kwargs)
    except Exception as e:
        print(f"Error in update_strava_activity: {e}", file=sys.stderr)
        raise

@mcp.tool()
def update_athlete_profile(weight: Optional[float] = None):
    
    try:
        return update_athlete(weight)
    except Exception as e:
        print(f"Error in update_athlete_profile: {e}", file=sys.stderr)
        raise

@mcp.tool()
def star_strava_segment(segment_id: int, starred: bool):
    
    try:
        return star_segment(segment_id, starred)
    except Exception as e:
        print(f"Error in star_strava_segment: {e}", file=sys.stderr)
        raise

@mcp.tool()
def upload_activity_file(file_path: str, name: Optional[str] = None, description: Optional[str] = None,
                        trainer: Optional[bool] = None, commute: Optional[bool] = None,
                        data_type: Optional[str] = None, external_id: Optional[str] = None):
    
    try:
        return create_upload(file_path, name, description, trainer, commute, data_type, external_id)
    except Exception as e:
        print(f"Error in upload_activity_file: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://activities/latest")
def latest_activities_resource():
    
    try:
        return get_latest_activities(per_page=30)
    except Exception as e:
        print(f"Error in latest_activities_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://activities/{activity_id}")  
def activity_details_resource(activity_id: str):
    
    try:
        return get_activity_by_id(int(activity_id))
    except Exception as e:
        print(f"Error in activity_details_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://activities/{activity_id}/comments")
def activity_comments_resource(activity_id: str):
    
    try:
        return get_activity_comments(int(activity_id))
    except Exception as e:
        print(f"Error in activity_comments_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://activities/{activity_id}/kudos")
def activity_kudoers_resource(activity_id: str):
    
    try:
        return get_activity_kudoers(int(activity_id))
    except Exception as e:
        print(f"Error in activity_kudoers_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://activities/{activity_id}/laps")
def activity_laps_resource(activity_id: str):
    
    try:
        return get_activity_laps(int(activity_id))
    except Exception as e:
        print(f"Error in activity_laps_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://activities/{activity_id}/zones")
def activity_zones_resource(activity_id: str):
    
    try:
        return get_activity_zones(int(activity_id))
    except Exception as e:
        print(f"Error in activity_zones_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://athlete")
def authenticated_athlete_resource():
    
    try:
        return get_authenticated_athlete()
    except Exception as e:
        print(f"Error in authenticated_athlete_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://athlete/zones")
def athlete_zones_resource():
    
    try:
        return get_athlete_zones()
    except Exception as e:
        print(f"Error in athlete_zones_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://athlete/{athlete_id}/stats")
def athlete_stats_resource(athlete_id: str):
    
    try:
        return get_athlete_stats(int(athlete_id))
    except Exception as e:
        print(f"Error in athlete_stats_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://athlete/clubs")
def athlete_clubs_resource():
    
    try:
        return get_athlete_clubs()
    except Exception as e:
        print(f"Error in athlete_clubs_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://clubs/{club_id}")
def club_details_resource(club_id: str):
    
    try:
        return get_club_by_id(int(club_id))
    except Exception as e:
        print(f"Error in club_details_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://clubs/{club_id}/activities")
def club_activities_resource(club_id: str):
    
    try:
        return get_club_activities(int(club_id))
    except Exception as e:
        print(f"Error in club_activities_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://clubs/{club_id}/members")
def club_members_resource(club_id: str):
    
    try:
        return get_club_members(int(club_id))
    except Exception as e:
        print(f"Error in club_members_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://clubs/{club_id}/admins")
def club_admins_resource(club_id: str):
    
    try:
        return get_club_administrators(int(club_id))
    except Exception as e:
        print(f"Error in club_admins_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://gear/{gear_id}")
def gear_details_resource(gear_id: str):
    
    try:
        return get_gear_by_id(gear_id)
    except Exception as e:
        print(f"Error in gear_details_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://routes/{route_id}")
def route_details_resource(route_id: str):
    
    try:
        return get_route_by_id(int(route_id))
    except Exception as e:
        print(f"Error in route_details_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://routes/{route_id}/gpx")
def route_gpx_resource(route_id: str):
    
    try:
        return get_route_gpx(int(route_id))
    except Exception as e:
        print(f"Error in route_gpx_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://routes/{route_id}/tcx")
def route_tcx_resource(route_id: str):
    
    try:
        return get_route_tcx(int(route_id))
    except Exception as e:
        print(f"Error in route_tcx_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://athletes/{athlete_id}/routes")
def athlete_routes_resource(athlete_id: str):
    
    try:
        return get_athlete_routes(int(athlete_id))
    except Exception as e:
        print(f"Error in athlete_routes_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://segments/starred")
def starred_segments_resource():
    
    try:
        return get_starred_segments()
    except Exception as e:
        print(f"Error in starred_segments_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://segments/{segment_id}")
def segment_details_resource(segment_id: str):
    
    try:
        return get_segment_by_id(int(segment_id))
    except Exception as e:
        print(f"Error in segment_details_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://segment_efforts/{effort_id}")
def segment_effort_details_resource(effort_id: str):
    
    try:
        return get_segment_effort_by_id(int(effort_id))
    except Exception as e:
        print(f"Error in segment_effort_details_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://activities/{activity_id}/streams")
def activity_streams_resource(activity_id: str):
    
    try:
        keys = ["latlng", "distance", "altitude", "time"]
        return get_activity_streams(int(activity_id), keys)
    except Exception as e:
        print(f"Error in activity_streams_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://routes/{route_id}/streams")
def route_streams_resource(route_id: str):
    
    try:
        return get_route_streams(int(route_id))
    except Exception as e:
        print(f"Error in route_streams_resource: {e}", file=sys.stderr)
        raise

@mcp.resource("strava://uploads/{upload_id}")
def upload_status_resource(upload_id: str):
    
    try:
        return get_upload_by_id(int(upload_id))
    except Exception as e:
        print(f"Error in upload_status_resource: {e}", file=sys.stderr)
        raise

@mcp.tool()
def search_activities(limit: int = 10, before_timestamp: Optional[int] = None, 
                     after_timestamp: Optional[int] = None, page: int = 1):
    
    try:
        return get_latest_activities(before=before_timestamp, after=after_timestamp, 
                                   page=page, per_page=limit)
    except Exception as e:
        print(f"Error in search_activities: {e}", file=sys.stderr)
        raise

@mcp.tool()
def explore_segments_in_area(southwest_lat: float, southwest_lng: float, 
                           northeast_lat: float, northeast_lng: float,
                           activity_type: Optional[str] = None, min_category: Optional[int] = None,
                           max_category: Optional[int] = None):
    
    try:
        bounds = [southwest_lat, southwest_lng, northeast_lat, northeast_lng]
        return explore_segments(bounds, activity_type, min_category, max_category)
    except Exception as e:
        print(f"Error in explore_segments_in_area: {e}", file=sys.stderr)
        raise

@mcp.tool()
def get_segment_efforts_for_segment(segment_id: int, start_date: Optional[str] = None,
                                  end_date: Optional[str] = None, limit: int = 30):
    
    try:
        return get_segment_efforts(segment_id, start_date, end_date, limit)
    except Exception as e:
        print(f"Error in get_segment_efforts_for_segment: {e}", file=sys.stderr)
        raise

@mcp.tool()
def get_activity_stream_data(activity_id: int, stream_types: List[str]):
    
    try:
        return get_activity_streams(activity_id, stream_types)
    except Exception as e:
        print(f"Error in get_activity_stream_data: {e}", file=sys.stderr)
        raise

print("Registered all tools and resources", file=sys.stderr)

def run_server():
    try:
        print("Starting MCP server...", file=sys.stderr)
        mcp.run()
    except Exception as e:
        print(f"Error starting server: {e}", file=sys.stderr)
        raise
    
def main():
    run_server()
    
if __name__ == "__main__":
    main()