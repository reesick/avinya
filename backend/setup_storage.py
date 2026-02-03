"""
Setup script to create Supabase storage buckets
Run this to create the required storage buckets for video uploads
"""

from app.core.database import supabase
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_storage_buckets():
    """Create required storage buckets in Supabase"""
    
    buckets_to_create = [
        {
            "name": "videos",
            "public": True,
            "file_size_limit": 524288000,  # 500 MB
            "allowed_mime_types": ["video/mp4", "video/webm", "video/ogg"]
        },
        {
            "name": "thumbnails",
            "public": True,
            "file_size_limit": 5242880,  # 5 MB
            "allowed_mime_types": ["image/png", "image/jpeg", "image/jpg", "image/webp"]
        }
    ]
    
    print("🔵 Checking Supabase storage buckets...\n")
    
    # List existing buckets
    try:
        existing_buckets = supabase.storage.list_buckets()
        existing_bucket_names = [b.name for b in existing_buckets]
        print(f"📦 Existing buckets: {existing_bucket_names}\n")
    except Exception as e:
        logger.error(f"❌ Error listing buckets: {e}")
        print(f"❌ Error listing buckets: {e}")
        print("⚠️  Make sure your SUPABASE_KEY has storage admin permissions\n")
        return
    
    # Create missing buckets
    for bucket_config in buckets_to_create:
        bucket_name = bucket_config["name"]
        
        if bucket_name in existing_bucket_names:
            print(f"✅ Bucket '{bucket_name}' already exists")
        else:
            try:
                print(f"🔵 Creating bucket '{bucket_name}'...")
                
                supabase.storage.create_bucket(
                    bucket_name,
                    options={
                        "public": bucket_config["public"],
                        "file_size_limit": bucket_config["file_size_limit"],
                        "allowed_mime_types": bucket_config["allowed_mime_types"]
                    }
                )
                
                print(f"✅ Created bucket '{bucket_name}'")
                
            except Exception as e:
                logger.error(f"❌ Error creating bucket '{bucket_name}': {e}")
                print(f"❌ Error creating bucket '{bucket_name}': {e}")
                print("\n💡 Manual Setup Instructions:")
                print(f"   1. Go to Supabase Dashboard → Storage")
                print(f"   2. Click 'Create bucket'")
                print(f"   3. Name: {bucket_name}")
                print(f"   4. Make it PUBLIC")
                print(f"   5. Click 'Create bucket'\n")
    
    print("\n✅ Storage setup complete!")
    print("\n📊 Final bucket list:")
    
    try:
        final_buckets = supabase.storage.list_buckets()
        for bucket in final_buckets:
            print(f"   - {bucket.name} (public: {bucket.public})")
    except Exception as e:
        logger.error(f"Error listing final buckets: {e}")

if __name__ == "__main__":
    setup_storage_buckets()
