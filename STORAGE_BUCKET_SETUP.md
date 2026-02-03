# Supabase Storage Bucket Setup Guide

## Storage Buckets Status

✅ The buckets `videos` and `thumbnails` have been created in your Supabase project.

## Common Issues and Solutions

### 1. **Storage Access Policies (RLS)**

The most common issue with Supabase storage is missing or incorrect Row Level Security (RLS) policies. Here's how to fix it:

#### Step-by-Step Guide:

1. **Go to Supabase Dashboard**
   - Navigate to: https://supabase.com/dashboard
   - Select your project

2. **Navigate to Storage**
   - Click on "Storage" in the left sidebar
   - You should see `videos` and `thumbnails` buckets

3. **Configure Policies for `videos` Bucket**
   - Click on the `videos` bucket
   - Click on "Policies" tab
   - Click "New Policy"

   **Policy 1: Allow Public Read Access**
   ```sql
   CREATE POLICY "Public Access"
   ON storage.objects FOR SELECT
   USING ( bucket_id = 'videos' );
   ```

   **Policy 2: Allow Authenticated Users to Upload**
   ```sql
   CREATE POLICY "Authenticated users can upload videos"
   ON storage.objects FOR INSERT
   WITH CHECK (
     bucket_id = 'videos'
     AND auth.role() = 'authenticated'
   );
   ```

   **Policy 3: Allow Users to Update Their Own Videos**
   ```sql
   CREATE POLICY "Users can update own videos"
   ON storage.objects FOR UPDATE
   USING (
     bucket_id = 'videos'
     AND auth.uid()::text = (storage.foldername(name))[1]
   );
   ```

   **Policy 4: Allow Users to Delete Their Own Videos**
   ```sql
   CREATE POLICY "Users can delete own videos"
   ON storage.objects FOR DELETE
   USING (
     bucket_id = 'videos'
     AND auth.uid()::text = (storage.foldername(name))[1]
   );
   ```

4. **Configure Policies for `thumbnails` Bucket**
   - Repeat the same process for the `thumbnails` bucket
   - Replace `'videos'` with `'thumbnails'` in all policies

#### Quick Setup SQL (Run in SQL Editor)

```sql
-- Videos bucket policies
CREATE POLICY "Public read access for videos"
ON storage.objects FOR SELECT
USING ( bucket_id = 'videos' );

CREATE POLICY "Authenticated upload for videos"
ON storage.objects FOR INSERT
WITH CHECK (
  bucket_id = 'videos'
  AND auth.role() = 'authenticated'
);

CREATE POLICY "Users update own videos"
ON storage.objects FOR UPDATE
USING (
  bucket_id = 'videos'
  AND auth.uid()::text = (storage.foldername(name))[1]
);

CREATE POLICY "Users delete own videos"
ON storage.objects FOR DELETE
USING (
  bucket_id = 'videos'
  AND auth.uid()::text = (storage.foldername(name))[1]
);

-- Thumbnails bucket policies
CREATE POLICY "Public read access for thumbnails"
ON storage.objects FOR SELECT
USING ( bucket_id = 'thumbnails' );

CREATE POLICY "Authenticated upload for thumbnails"
ON storage.objects FOR INSERT
WITH CHECK (
  bucket_id = 'thumbnails'
  AND auth.role() = 'authenticated'
);

CREATE POLICY "Users update own thumbnails"
ON storage.objects FOR UPDATE
USING (
  bucket_id = 'thumbnails'
  AND auth.uid()::text = (storage.foldername(name))[1]
);

CREATE POLICY "Users delete own thumbnails"
ON storage.objects FOR DELETE
USING (
  bucket_id = 'thumbnails'
  AND auth.uid()::text = (storage.foldername(name))[1]
);
```

### 2. **Verify Bucket Configuration**

Make sure both buckets are configured as:
- ✅ **Public**: Yes (allows public read access to videos)
- ✅ **File size limit**: 
  - Videos: 500 MB (524288000 bytes)
  - Thumbnails: 5 MB (5242880 bytes)
- ✅ **Allowed MIME types**:
  - Videos: `video/mp4`, `video/webm`, `video/ogg`
  - Thumbnails: `image/png`, `image/jpeg`, `image/jpg`, `image/webp`

### 3. **Test Upload**

After configuring policies:

1. **Restart the backend server**:
   ```powershell
   cd E:\VScode\Avinya\backend
   conda activate edutube
   uvicorn app.main:app --reload --port 8000
   ```

2. **Test video upload**:
   - Login to the app
   - Navigate to Upload page
   - Try uploading a small video file

### 4. **Check Backend Logs**

If you still encounter errors, check the backend terminal for detailed error messages:
- Look for "Supabase storage error" messages
- Check for authentication issues
- Verify the file upload response

### 5. **Environment Variables**

Verify your `.env` file has the correct Supabase credentials:
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key-or-service-role-key
```

**Important**: For file uploads, you may need the **service role key** instead of the anon key, as it bypasses RLS policies.

## Troubleshooting Commands

### Check if buckets exist:
```powershell
cd backend
conda activate edutube
python setup_storage.py
```

### Test video endpoint:
```powershell
curl http://localhost:8000/api/videos/test-connection
```

### Check backend health:
```powershell
curl http://localhost:8000/health
```

## Next Steps

1. ✅ Buckets created: `videos` and `thumbnails`
2. ⚠️ **Configure RLS policies** (see SQL above)
3. ⚠️ **Verify bucket is set to Public**
4. ⚠️ **Check if using service role key for uploads**
5. ✅ Test upload after configuration

---

**Need Help?**
- Check Supabase docs: https://supabase.com/docs/guides/storage
- Verify policies in Dashboard → Storage → [bucket] → Policies
