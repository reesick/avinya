import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { LearningProvider } from './contexts/LearningContext'
import Layout from './components/Layout'
import OnboardingPage from './pages/OnboardingPage'
import DashboardPage from './pages/DashboardPage'
import VideoLearningPage from './pages/VideoLearningPage'
import QuizPage from './pages/QuizPage'
import RoadmapPage from './pages/RoadmapPage'
import AnalyticsPage from './pages/AnalyticsPage'

function App() {
  return (
    <BrowserRouter>
      <LearningProvider>
        <Routes>
          <Route path="/onboarding" element={<OnboardingPage />} />
          <Route path="/" element={<Layout />}>
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="dashboard" element={<DashboardPage />} />
            <Route path="video/:videoId" element={<VideoLearningPage />} />
            <Route path="quiz/:videoId" element={<QuizPage />} />
            <Route path="roadmap" element={<RoadmapPage />} />
            <Route path="analytics" element={<AnalyticsPage />} />
          </Route>
        </Routes>
      </LearningProvider>
    </BrowserRouter>
  )
}

export default App
