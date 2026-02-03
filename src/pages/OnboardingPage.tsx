import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useLearning } from '../contexts/LearningContext'
import { useAuthStore } from '../store/authStore'
import { interactionService } from '../services/interactionService'
import Button from '../components/Button'
import ChipToggle from '../components/ChipToggle'
import PillSelector from '../components/PillSelector'
import ProgressBar from '../components/ProgressBar'
import { BookOpen, ArrowRight, ArrowLeft } from 'lucide-react'

const INTERESTS = [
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
]

const GOALS = [
  'Get a job',
  'Build a project',
  'Learn new skills',
  'Career advancement',
  'Personal growth',
  'Freelancing',
]

const LEVELS = ['beginner', 'intermediate', 'advanced'] as const

const TIME_OPTIONS = [
  '1-2 hours/week',
  '3-5 hours/week',
  '6-10 hours/week',
  '10+ hours/week',
]

const OnboardingPage = () => {
  const navigate = useNavigate()
  const { updateOnboarding } = useLearning()
  const { user } = useAuthStore()
  const [step, setStep] = useState(1)
  const [formData, setFormData] = useState({
    name: '',
    interests: [] as string[],
    goals: [] as string[],
    preferredLevel: 'beginner' as 'beginner' | 'intermediate' | 'advanced',
    timeAvailability: '3-5 hours/week',
  })

  const totalSteps = 5
  const progress = (step / totalSteps) * 100

  const toggleInterest = (interest: string) => {
    setFormData(prev => ({
      ...prev,
      interests: prev.interests.includes(interest)
        ? prev.interests.filter(i => i !== interest)
        : [...prev.interests, interest],
    }))
  }

  const toggleGoal = (goal: string) => {
    setFormData(prev => ({
      ...prev,
      goals: prev.goals.includes(goal)
        ? prev.goals.filter(g => g !== goal)
        : [...prev.goals, goal],
    }))
  }

  const handleComplete = async () => {
    updateOnboarding(formData)

    if (user?.id && formData.interests.length > 0) {
      try {
        console.log('Saving interests to backend:', formData.interests)
        console.log('User ID:', user.id)
        const result = await interactionService.logSkills(formData.interests)
        console.log('Skills saved successfully:', result)
      } catch (error) {
        console.error('Failed to save skills:', error)
        // Don't block navigation but log the error
      }
    } else {
      console.warn('Skipping skill sync:', { userId: user?.id, interestsCount: formData.interests.length })
    }

    navigate('/dashboard')
  }

  const canProceed = () => {
    switch (step) {
      case 1:
        return formData.name.trim().length > 0
      case 2:
        return formData.interests.length > 0
      case 3:
        return formData.goals.length > 0
      case 4:
      case 5:
        return true
      default:
        return false
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 via-blue-50 to-purple-50 flex items-center justify-center p-4">
      <div className="w-full max-w-2xl">
        <div className="text-center mb-8">
          <div className="inline-flex items-center gap-2 mb-4">
            <BookOpen className="w-10 h-10 text-primary-600" />
            <h1 className="text-3xl font-bold text-gray-900">Avinya</h1>
          </div>
          <p className="text-gray-600">Let's personalize your learning journey</p>
        </div>

        <div className="bg-white rounded-2xl shadow-xl p-8">
          <ProgressBar progress={progress} className="mb-8" height="sm" />

          {/* Step 1: Name */}
          {step === 1 && (
            <div className="space-y-6 animate-fade-in">
              <div>
                <h2 className="text-2xl font-bold text-gray-900 mb-2">
                  What's your name?
                </h2>
                <p className="text-gray-600">Let's start with the basics</p>
              </div>
              <input
                type="text"
                value={formData.name}
                onChange={e => setFormData(prev => ({ ...prev, name: e.target.value }))}
                placeholder="Enter your name"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 text-lg"
                autoFocus
              />
            </div>
          )}

          {/* Step 2: Interests */}
          {step === 2 && (
            <div className="space-y-6 animate-fade-in">
              <div>
                <h2 className="text-2xl font-bold text-gray-900 mb-2">
                  What interests you?
                </h2>
                <p className="text-gray-600">Select all that apply</p>
              </div>
              <div className="flex flex-wrap gap-3">
                {INTERESTS.map(interest => (
                  <ChipToggle
                    key={interest}
                    label={interest}
                    selected={formData.interests.includes(interest)}
                    onClick={() => toggleInterest(interest)}
                  />
                ))}
              </div>
            </div>
          )}

          {/* Step 3: Goals */}
          {step === 3 && (
            <div className="space-y-6 animate-fade-in">
              <div>
                <h2 className="text-2xl font-bold text-gray-900 mb-2">
                  What are your goals?
                </h2>
                <p className="text-gray-600">Choose your learning objectives</p>
              </div>
              <div className="flex flex-wrap gap-3">
                {GOALS.map(goal => (
                  <ChipToggle
                    key={goal}
                    label={goal}
                    selected={formData.goals.includes(goal)}
                    onClick={() => toggleGoal(goal)}
                  />
                ))}
              </div>
            </div>
          )}

          {/* Step 4: Level */}
          {step === 4 && (
            <div className="space-y-6 animate-fade-in">
              <div>
                <h2 className="text-2xl font-bold text-gray-900 mb-2">
                  What's your experience level?
                </h2>
                <p className="text-gray-600">Help us recommend the right content</p>
              </div>
              <PillSelector
                options={[...LEVELS]}
                selected={formData.preferredLevel}
                onChange={value =>
                  setFormData(prev => ({
                    ...prev,
                    preferredLevel: value as typeof LEVELS[number],
                  }))
                }
                className="w-full flex justify-center"
              />
            </div>
          )}

          {/* Step 5: Time Availability */}
          {step === 5 && (
            <div className="space-y-6 animate-fade-in">
              <div>
                <h2 className="text-2xl font-bold text-gray-900 mb-2">
                  How much time can you dedicate?
                </h2>
                <p className="text-gray-600">We'll help you stay on track</p>
              </div>
              <div className="space-y-3">
                {TIME_OPTIONS.map(option => (
                  <button
                    key={option}
                    onClick={() =>
                      setFormData(prev => ({ ...prev, timeAvailability: option }))
                    }
                    className={`w-full p-4 rounded-lg border-2 text-left transition-all ${
                      formData.timeAvailability === option
                        ? 'border-primary-500 bg-primary-50'
                        : 'border-gray-200 hover:border-primary-300'
                    }`}
                  >
                    <span className="font-medium text-gray-900">{option}</span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Navigation */}
          <div className="flex gap-3 mt-8">
            {step > 1 && (
              <Button
                variant="outline"
                onClick={() => setStep(step - 1)}
                className="flex items-center gap-2"
              >
                <ArrowLeft className="w-4 h-4" />
                Back
              </Button>
            )}
            {step < totalSteps ? (
              <Button
                onClick={() => setStep(step + 1)}
                disabled={!canProceed()}
                fullWidth
                className="flex items-center justify-center gap-2"
              >
                Continue
                <ArrowRight className="w-4 h-4" />
              </Button>
            ) : (
              <Button
                onClick={handleComplete}
                disabled={!canProceed()}
                fullWidth
                className="flex items-center justify-center gap-2"
              >
                Get Started
                <ArrowRight className="w-4 h-4" />
              </Button>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default OnboardingPage
