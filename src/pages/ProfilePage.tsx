import { useEffect, useMemo, useState } from 'react'
import { useAuthStore } from '../store/authStore'
import { useWatchedVideos } from '../hooks/useWatchedVideos'
import { User, Mail, ShieldCheck, LogOut, PlayCircle, Pencil, Save, X } from 'lucide-react'
import authService, { UserProfile as AuthUserProfile } from '../services/authService'
import { interactionService } from '../services/interactionService'
import ChipToggle from '../components/ChipToggle'
import PillSelector from '../components/PillSelector'
import { useQueryClient } from '@tanstack/react-query'

const ProfilePage = () => {
  const { user, logout, login } = useAuthStore()
  const { data: watchedVideos = [], isLoading } = useWatchedVideos(user?.id || '')
  const queryClient = useQueryClient()
  const [profile, setProfile] = useState<AuthUserProfile | null>(null)
  const [isEditing, setIsEditing] = useState(false)
  const [isSaving, setIsSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  const [form, setForm] = useState({
    name: '',
    interests: [] as string[],
    goals: [] as string[],
    preferredLevel: 'beginner' as 'beginner' | 'intermediate' | 'advanced',
    timeAvailability: '3-5 hours/week',
  })

  const INTERESTS = useMemo(
    () => [
      'React',
      'TypeScript',
      'JavaScript',
      'CSS',
      'Node.js',
      'Python',
      'Data Science',
      'Machine Learning',
      'Web Design',
      'Mobile Development',
    ],
    []
  )

  const GOALS = useMemo(
    () => [
      'Get a job',
      'Build a project',
      'Learn new skills',
      'Career advancement',
      'Personal growth',
      'Freelancing',
    ],
    []
  )

  const LEVELS = useMemo(() => ['beginner', 'intermediate', 'advanced'] as const, [])
  const TIME_OPTIONS = useMemo(
    () => ['1-2 hours/week', '3-5 hours/week', '6-10 hours/week', '10+ hours/week'],
    []
  )

  useEffect(() => {
    let isMounted = true
    const loadProfile = async () => {
      try {
        const data = await authService.getCurrentUser()
        if (!isMounted) return
        setProfile(data)
        setForm({
          name: data.full_name || '',
          interests: data.interests || [],
          goals: (data.goals as string[]) || [],
          preferredLevel: (data.skill_level as 'beginner' | 'intermediate' | 'advanced') || 'beginner',
          timeAvailability: data.preferred_duration || '3-5 hours/week',
        })
      } catch (err: any) {
        if (!isMounted) return
        setError(err?.message || 'Failed to load profile')
      }
    }

    loadProfile()
    return () => {
      isMounted = false
    }
  }, [])

  const toggleInterest = (interest: string) => {
    setForm((prev) => ({
      ...prev,
      interests: prev.interests.includes(interest)
        ? prev.interests.filter((i) => i !== interest)
        : [...prev.interests, interest],
    }))
  }

  const toggleGoal = (goal: string) => {
    setForm((prev) => ({
      ...prev,
      goals: prev.goals.includes(goal)
        ? prev.goals.filter((g) => g !== goal)
        : [...prev.goals, goal],
    }))
  }

  const handleSave = async () => {
    setError(null)
    setSuccess(null)
    setIsSaving(true)
    try {
      const updated = await authService.updateProfile({
        full_name: form.name,
        interests: form.interests,
        goals: form.goals,
        skill_level: form.preferredLevel,
        preferred_duration: form.timeAvailability,
      })

      await interactionService.logSkills(form.interests)

      setProfile(updated)
      setIsEditing(false)
      setSuccess('Profile updated successfully')

      login({
        id: user?.id || updated.user_id,
        email: updated.email,
        fullName: updated.full_name,
      })

      queryClient.invalidateQueries({ queryKey: ['recommendations'] })
    } catch (err: any) {
      setError(err?.response?.data?.detail || err?.message || 'Failed to update profile')
    } finally {
      setIsSaving(false)
    }
  }

  const handleLogout = () => {
    logout()
    authService.logout()
  }

  return (
    <div className="space-y-6">
      <section className="bg-white rounded-lg border border-gray-200 p-6 md:p-8 relative overflow-hidden">
        <div className="absolute -top-10 -right-10 w-48 h-48 bg-gray-100 rounded-full blur-3xl animate-blob" />
        <div className="absolute -bottom-10 -left-10 w-48 h-48 bg-gray-200 rounded-full blur-3xl animate-blob-reverse" />
        <div className="relative flex items-center gap-3">
          <div className="w-12 h-12 rounded-xl bg-gray-800 flex items-center justify-center">
            <User size={22} className="text-white" />
          </div>
          <div>
            <p className="text-sm text-gray-600">Account</p>
            <h1 className="text-2xl md:text-3xl font-bold text-gray-900">Profile</h1>
          </div>
        </div>
        <p className="text-sm text-gray-600 mt-3">Manage your account, preferences, and security settings.</p>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <div className="flex items-center gap-2 text-sm text-gray-600 mb-2">
            <User size={16} className="text-gray-700" />
            Name
          </div>
          <p className="text-xl font-semibold text-gray-900">{profile?.full_name || user?.fullName || 'Learner'}</p>
        </div>
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <div className="flex items-center gap-2 text-sm text-gray-600 mb-2">
            <Mail size={16} className="text-gray-700" />
            Email
          </div>
          <p className="text-xl font-semibold text-gray-900">{profile?.email || user?.email || 'demo@edutube.ai'}</p>
        </div>
      </section>

      <section className="bg-white rounded-lg border border-gray-200 p-6">
        <div className="flex items-center justify-between gap-4">
          <div>
            <h2 className="text-lg font-semibold text-gray-900">Learning Preferences</h2>
            <p className="text-sm text-gray-600">Update your interests to refresh recommendations.</p>
          </div>
          <button
            type="button"
            onClick={() => {
              setIsEditing((prev) => !prev)
              setError(null)
              setSuccess(null)
            }}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-gray-300 text-gray-700 hover:bg-gray-50"
          >
            {isEditing ? <X size={16} /> : <Pencil size={16} />}
            {isEditing ? 'Cancel' : 'Edit Profile'}
          </button>
        </div>

        {error && (
          <div className="mt-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            {error}
          </div>
        )}
        {success && (
          <div className="mt-4 rounded-lg border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-700">
            {success}
          </div>
        )}

        {isEditing ? (
          <div className="mt-6 space-y-6">
            <div>
              <label className="text-sm text-gray-700">Full Name</label>
              <input
                value={form.name}
                onChange={(e) => setForm((prev) => ({ ...prev, name: e.target.value }))}
                className="mt-2 w-full rounded-lg border border-gray-300 bg-white px-4 py-2 text-gray-900 focus:outline-none focus:ring-2 focus:ring-gray-500"
              />
            </div>

            <div>
              <p className="text-sm text-gray-700 mb-3">Interests</p>
              <div className="flex flex-wrap gap-2">
                {INTERESTS.map((interest) => (
                  <ChipToggle
                    key={interest}
                    label={interest}
                    selected={form.interests.includes(interest)}
                    onClick={() => toggleInterest(interest)}
                  />
                ))}
              </div>
            </div>

            <div>
              <p className="text-sm text-gray-700 mb-3">Goals</p>
              <div className="flex flex-wrap gap-2">
                {GOALS.map((goal) => (
                  <ChipToggle
                    key={goal}
                    label={goal}
                    selected={form.goals.includes(goal)}
                    onClick={() => toggleGoal(goal)}
                  />
                ))}
              </div>
            </div>

            <div>
              <p className="text-sm text-gray-700 mb-3">Skill Level</p>
              <PillSelector
                options={LEVELS as unknown as string[]}
                selected={form.preferredLevel}
                onChange={(value) => setForm((prev) => ({ ...prev, preferredLevel: value as any }))}
              />
            </div>

            <div>
              <p className="text-sm text-gray-700 mb-3">Time Availability</p>
              <PillSelector
                options={TIME_OPTIONS}
                selected={form.timeAvailability}
                onChange={(value) => setForm((prev) => ({ ...prev, timeAvailability: value }))}
              />
            </div>

            <button
              type="button"
              onClick={handleSave}
              disabled={isSaving}
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-gray-900 text-white font-semibold shadow hover:bg-gray-800 disabled:opacity-60"
            >
              <Save size={16} />
              {isSaving ? 'Saving...' : 'Save Changes'}
            </button>
          </div>
        ) : (
          <div className="mt-6 space-y-4 text-sm text-gray-700">
            <div>
              <p className="text-gray-600">Interests</p>
              <div className="mt-2 flex flex-wrap gap-2">
                {(profile?.interests || []).length ? (
                  (profile?.interests || []).map((interest) => (
                    <span key={interest} className="px-3 py-1 rounded-full bg-gray-100 text-gray-800 text-xs">
                      {interest}
                    </span>
                  ))
                ) : (
                  <span className="text-gray-500">No interests selected</span>
                )}
              </div>
            </div>
            <div>
              <p className="text-gray-600">Goals</p>
              <div className="mt-2 flex flex-wrap gap-2">
                {(profile?.goals as string[] | undefined)?.length ? (
                  (profile?.goals as string[]).map((goal) => (
                    <span key={goal} className="px-3 py-1 rounded-full bg-gray-100 text-gray-800 text-xs">
                      {goal}
                    </span>
                  ))
                ) : (
                  <span className="text-gray-500">No goals selected</span>
                )}
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <p className="text-gray-600">Skill Level</p>
                <p className="text-gray-900 font-semibold capitalize">{profile?.skill_level || 'beginner'}</p>
              </div>
              <div>
                <p className="text-gray-600">Time Availability</p>
                <p className="text-gray-900 font-semibold">{profile?.preferred_duration || '3-5 hours/week'}</p>
              </div>
            </div>
          </div>
        )}
      </section>

      <section className="bg-white rounded-lg border border-gray-200 p-6 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-green-100 flex items-center justify-center">
            <ShieldCheck size={18} className="text-green-600" />
          </div>
          <div>
            <p className="text-sm text-gray-600">Account Status</p>
            <p className="text-gray-900 font-semibold">Verified</p>
          </div>
        </div>
        <span className="px-3 py-1 rounded-full bg-gray-100 text-gray-700 text-xs font-medium">Premium Learner</span>
      </section>

      {/* Watched Videos Section */}
      <section className="bg-white rounded-lg border border-gray-200 p-6">
        <div className="flex items-center gap-2 mb-4">
          <PlayCircle size={20} className="text-gray-700" />
          <h2 className="text-lg font-semibold text-gray-900">Videos Watched ({watchedVideos.length})</h2>
        </div>
        
        {isLoading ? (
          <p className="text-gray-600">Loading watched videos...</p>
        ) : watchedVideos.length > 0 ? (
          <div className="space-y-3">
            {watchedVideos.slice(0, 10).map((video, idx) => (
              <div key={idx} className="bg-gray-50 p-3 rounded-lg flex items-center justify-between">
                <div className="flex-1">
                  <p className="text-gray-900 font-medium text-sm">{video.title}</p>
                  <p className="text-gray-600 text-xs mt-1">
                    {video.category} • {video.completion_percentage}% watched
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-xs text-green-600 font-semibold">
                    {video.completion_percentage === 100 ? '✓ Completed' : 'In Progress'}
                  </p>
                </div>
              </div>
            ))}
            {watchedVideos.length > 10 && (
              <p className="text-xs text-gray-500 mt-2">+{watchedVideos.length - 10} more videos</p>
            )}
          </div>
        ) : (
          <p className="text-gray-600 text-sm">No videos watched yet. Start learning!</p>
        )}
      </section>

      <button
        onClick={handleLogout}
        className="inline-flex items-center gap-2 px-6 py-3 rounded-lg border border-red-300 text-red-700 hover:bg-red-50 transition-all"
      >
        <LogOut size={18} />
        Log out
      </button>
    </div>
  )
}

export default ProfilePage
