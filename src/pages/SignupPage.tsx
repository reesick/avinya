import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import AuthService from '../services/authService'
import { isEmail, isRequired } from '../utils/validators'
import { Mail, Lock, User, ArrowRight, CheckCircle2, Sparkles, Zap } from 'lucide-react'

const SignupPage = () => {
  const navigate = useNavigate()
  const { login } = useAuthStore()
  const [form, setForm] = useState({ fullName: '', email: '', password: '', confirmPassword: '' })
  const [error, setError] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [step, setStep] = useState(1)

  const passwordStrength = () => {
    let strength = 0
    if (form.password.length >= 8) strength++
    if (/[A-Z]/.test(form.password)) strength++
    if (/[0-9]/.test(form.password)) strength++
    if (/[^A-Za-z0-9]/.test(form.password)) strength++
    return strength
  }

  const handleNext = () => {
    if (!isRequired(form.fullName)) {
      setError('Please enter your full name.')
      return
    }
    setError('')
    setStep(2)
  }

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault()
    if (!isEmail(form.email)) {
      setError('Please enter a valid email address.')
      return
    }
    if (!isRequired(form.password) || form.password.length < 8) {
      setError('Password must be at least 8 characters long.')
      return
    }
    if (form.password !== form.confirmPassword) {
      setError('Passwords do not match.')
      return
    }

    setIsLoading(true)
    setError('')
    
    try {
      console.log('🔵 [SIGNUP] Starting signup with:', { email: form.email, fullName: form.fullName })
      
      // Call backend signup
      console.log('🔵 [SIGNUP] Calling API at: http://localhost:8000/api/auth/signup')
      const response = await AuthService.signup({
        email: form.email,
        password: form.password,
        full_name: form.fullName,
      })
      console.log('✅ [SIGNUP] Signup response received:', response)

      // Check if we got the token
      if (!response.access_token) {
        throw new Error('No access token received from signup')
      }

      // Fetch user profile to get full details
      console.log('🔵 [SIGNUP] Fetching user profile...')
      const userProfile = await AuthService.getCurrentUser()
      console.log('✅ [SIGNUP] User profile received:', userProfile)

      // Update auth store
      login({
        id: userProfile.user_id,
        email: userProfile.email,
        fullName: userProfile.full_name,
      })
      console.log('✅ [SIGNUP] Auth store updated, redirecting to onboarding...')

      // Redirect to onboarding or dashboard
      navigate('/onboarding')
    } catch (err: any) {
      console.error('❌ [SIGNUP] Error caught:', {
        message: err.message,
        response: err.response,
        status: err.response?.status,
        data: err.response?.data,
        stack: err.stack
      })
      
      let errorMessage = 'Signup failed. Please try again.'
      if (err.response?.data?.detail) {
        errorMessage = typeof err.response.data.detail === 'string' 
          ? err.response.data.detail 
          : JSON.stringify(err.response.data.detail)
      } else if (err.response?.status === 0) {
        errorMessage = 'Cannot connect to server. Please check if backend is running on port 8000.'
      } else if (err.message) {
        errorMessage = err.message
      }
      
      setError(errorMessage)
    } finally {
      console.log('🔵 [SIGNUP] Finally block - setting isLoading to false')
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-white flex items-center justify-center px-4 overflow-hidden relative">
      {/* Subtle background */}
      <div className="fixed inset-0 opacity-5">
        <div className="absolute top-0 right-0 w-96 h-96 bg-gray-200 rounded-full mix-blend-multiply filter blur-3xl animate-pulse"></div>
        <div className="absolute bottom-0 left-0 w-96 h-96 bg-gray-300 rounded-full mix-blend-multiply filter blur-3xl animate-pulse" style={{ animationDelay: '2s' }}></div>
      </div>

      <div className="relative z-10 w-full max-w-md">
        <div className="hidden lg:block absolute -left-32 top-1/2 -translate-y-1/2 w-64 h-64">
          <div className="absolute inset-0 bg-gradient-to-br from-gray-100 to-gray-200 rounded-3xl blur-2xl"></div>
        </div>

        {/* Form Container */}
        <div className="relative bg-white rounded-2xl border border-gray-200 p-8 shadow-lg">
          {/* Header */}
          <div className="space-y-2 mb-8">
            <div className="flex items-center gap-2 text-gray-600 mb-4">
              <Sparkles size={24} />
            </div>
            <h1 className="text-3xl font-bold text-gray-900">Join EduTube</h1>
            <p className="text-gray-600">Start your learning adventure today</p>
          </div>

          {/* Progress Steps */}
          <div className="flex gap-2 mb-8">
            {[1, 2].map((s) => (
              <div
                key={s}
                className={`h-1 flex-1 rounded-full transition-all ${
                  s <= step ? 'bg-gray-800' : 'bg-gray-200'
                }`}
              ></div>
            ))}
          </div>

          {/* Error Message */}
          {error && (
            <div className="mb-6 p-4 rounded-lg bg-red-50 border border-red-200 text-red-700 text-sm flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-red-500"></div>
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {step === 1 ? (
              <>
                {/* Full Name Input */}
                <div className="space-y-2">
                  <label className="text-sm font-semibold text-gray-700">Full Name</label>
                  <div className="relative">
                    <User size={18} className="absolute left-3 top-3.5 text-gray-500" />
                    <input
                      type="text"
                      value={form.fullName}
                      onChange={(e) => {
                        setForm({ ...form, fullName: e.target.value })
                        setError('')
                      }}
                      placeholder="John Doe"
                      className="w-full pl-10 pr-4 py-3 bg-white border border-gray-300 rounded-lg text-gray-900 placeholder-gray-500 focus:outline-none focus:border-gray-500 focus:bg-white transition-all"
                    />
                  </div>
                </div>

                <div className="pt-4">
                  <button
                    type="button"
                    onClick={handleNext}
                    className="w-full py-3 px-4 rounded-lg bg-gray-900 hover:bg-gray-800 text-white font-semibold transition-all duration-300 hover:shadow-lg flex items-center justify-center gap-2"
                  >
                    Next Step
                    <ArrowRight size={18} />
                  </button>
                </div>
              </>
            ) : (
              <>
                {/* Email Input */}
                <div className="space-y-2">
                  <label className="text-sm font-semibold text-gray-700">Email Address</label>
                  <div className="relative">
                    <Mail size={18} className="absolute left-3 top-3.5 text-gray-500" />
                    <input
                      type="email"
                      value={form.email}
                      onChange={(e) => {
                        setForm({ ...form, email: e.target.value })
                        setError('')
                      }}
                      placeholder="you@example.com"
                      className="w-full pl-10 pr-4 py-3 bg-white border border-gray-300 rounded-lg text-gray-900 placeholder-gray-500 focus:outline-none focus:border-gray-500 focus:bg-white transition-all"
                    />
                  </div>
                </div>

                {/* Password Input */}
                <div className="space-y-2">
                  <label className="text-sm font-semibold text-gray-700">Password</label>
                  <div className="relative">
                    <Lock size={18} className="absolute left-3 top-3.5 text-gray-500" />
                    <input
                      type="password"
                      value={form.password}
                      onChange={(e) => {
                        setForm({ ...form, password: e.target.value })
                        setError('')
                      }}
                      placeholder="••••••••"
                      className="w-full pl-10 pr-4 py-3 bg-white border border-gray-300 rounded-lg text-gray-900 placeholder-gray-500 focus:outline-none focus:border-gray-500 focus:bg-white transition-all"
                    />
                  </div>

                  {/* Password Strength Indicator */}
                  {form.password && (
                    <div className="space-y-2">
                      <div className="flex gap-1">
                        {[...Array(4)].map((_, i) => (
                          <div
                            key={i}
                            className={`h-1 flex-1 rounded-full transition-all ${
                              i < passwordStrength()
                                ? i < 2
                                  ? 'bg-red-500'
                                  : i < 3
                                  ? 'bg-yellow-500'
                                  : 'bg-green-500'
                                : 'bg-gray-200'
                            }`}
                          ></div>
                        ))}
                      </div>
                      <p className="text-xs text-gray-500">
                        {passwordStrength() < 2
                          ? 'Weak password'
                          : passwordStrength() < 3
                          ? 'Good password'
                          : 'Strong password'}
                      </p>
                    </div>
                  )}
                </div>

                {/* Confirm Password Input */}
                <div className="space-y-2">
                  <label className="text-sm font-semibold text-gray-700">Confirm Password</label>
                  <div className="relative">
                    <Lock size={18} className="absolute left-3 top-3.5 text-gray-500" />
                    <input
                      type="password"
                      value={form.confirmPassword}
                      onChange={(e) => {
                        setForm({ ...form, confirmPassword: e.target.value })
                        setError('')
                      }}
                      placeholder="••••••••"
                      className="w-full pl-10 pr-4 py-3 bg-white border border-gray-300 rounded-lg text-gray-900 placeholder-gray-500 focus:outline-none focus:border-gray-500 focus:bg-white transition-all"
                    />
                    {form.confirmPassword && form.password === form.confirmPassword && (
                      <CheckCircle2 size={18} className="absolute right-3 top-3.5 text-green-600" />
                    )}
                  </div>
                </div>

                {/* Benefits */}
                <div className="grid grid-cols-2 gap-2 pt-2 text-xs text-gray-500">
                  <div className="flex items-center gap-1">
                    <Zap size={14} className="text-gray-600" />
                    <span>Instant access</span>
                  </div>
                  <div className="flex items-center gap-1">
                    <Zap size={14} className="text-gray-600" />
                    <span>Personalized</span>
                  </div>
                </div>

                {/* Submit Button */}
                <div className="flex gap-2 pt-4">
                  <button
                    type="button"
                    onClick={() => {
                      setStep(1)
                      setError('')
                    }}
                    className="flex-1 py-3 px-4 rounded-lg border border-gray-300 text-gray-700 font-semibold hover:bg-gray-50 transition-all"
                  >
                    Back
                  </button>
                  <button
                    type="submit"
                    disabled={isLoading}
                    className="flex-1 py-3 px-4 rounded-lg bg-gray-900 hover:bg-gray-800 text-white font-semibold transition-all duration-300 hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                  >
                    {isLoading ? (
                      <>
                        <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                        Creating...
                      </>
                    ) : (
                      <>
                        Create Account
                        <ArrowRight size={18} />
                      </>
                    )}
                  </button>
                </div>
              </>
            )}
          </form>

          {/* Divider */}
          {step === 1 && (
            <>
              <div className="my-6 flex items-center gap-3">
                <div className="flex-1 h-px bg-gradient-to-r from-transparent to-gray-300"></div>
                <span className="text-sm text-gray-500">Already have an account?</span>
                <div className="flex-1 h-px bg-gradient-to-l from-transparent to-gray-300"></div>
              </div>

              <Link
                to="/login"
                className="block w-full py-3 px-4 rounded-lg border border-gray-300 text-gray-700 text-center font-semibold hover:bg-gray-50 transition-all"
              >
                Sign In
              </Link>
            </>
          )}
        </div>

        {/* Footer note */}
        {step === 1 && (
          <p className="text-center text-sm text-gray-500 mt-6">
            By signing up, you agree to our{' '}
            <a href="#" className="text-gray-700 hover:text-gray-900">
              Terms of Service
            </a>
            {' '}and{' '}
            <a href="#" className="text-gray-700 hover:text-gray-900">
              Privacy Policy
            </a>
          </p>
        )}
      </div>
    </div>
  )
}

export default SignupPage
