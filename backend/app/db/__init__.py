"""
EduTube DB Package
"""
from app.db.crud_users import (
    create_user_profile,
    get_user_profile,
    get_user_profile_by_id,
    update_user_profile,
    update_skill_level,
    increment_watch_stats
)
from app.db.crud_videos import (
    create_video,
    get_video_by_id,
    get_videos,
    get_videos_count,
    get_videos_by_ids,
    increment_video_views,
    update_video_stats,
    search_videos
)
from app.db.crud_interactions import (
    log_watch_interaction,
    update_interaction_quiz_score,
    update_interaction_like,
    get_user_interactions,
    get_interaction,
    get_all_interactions,
    get_high_engagement_videos
)
from app.db.queries import (
    get_quiz_by_video,
    create_quiz,
    save_quiz_result,
    get_user_quiz_results,
    get_user_weak_topics,
    get_roadmap_options,
    create_user_roadmap,
    get_user_roadmaps,
    update_roadmap_progress,
    get_cached_recommendations,
    cache_recommendations,
    invalidate_recommendations_cache
)
