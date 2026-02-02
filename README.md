# Avinya - AI-Powered Learning Platform

A modern, personalized learning platform built with React and TypeScript for hackathon showcase.

## Features

- 🎯 Personalized learning paths based on user interests and goals
- 📹 Interactive video lessons with YouTube integration
- 📝 Quizzes with immediate feedback
- 🗺️ Visual learning roadmap
- 📊 Analytics and progress tracking
- 💬 AI chatbot tutor (UI only)
- 🔥 Learning streaks and gamification

## Tech Stack

- **React 18** with TypeScript
- **React Router** for navigation
- **Tailwind CSS** for styling
- **Context API** for state management
- **Vite** for build tooling
- **Lucide React** for icons

## Getting Started

### Prerequisites

- Node.js 16+ and npm

### Installation

1. Clone the repository
2. Install dependencies:

```bash
npm install
```

### Development

Run the development server:

```bash
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

### Build

Create a production build:

```bash
npm run build
```

Preview the production build:

```bash
npm run preview
```

## Project Structure

```
src/
├── components/     # Reusable UI components
├── pages/          # Page components
├── contexts/       # React Context providers
├── data/           # Mock data files
├── api/            # Mock API functions
├── types/          # TypeScript type definitions
└── App.tsx         # Main app component
```

## Features Overview

### Onboarding
Multi-step form to capture user interests, goals, experience level, and time availability.

### Dashboard
Personalized dashboard with:
- Continue learning card
- Quick stats (streak, accuracy, hours)
- Recommended videos

### Video Learning
- YouTube video player
- Self-assessment options
- Lesson notes
- Quiz access

### Quizzes
- Multiple choice questions
- Immediate feedback
- Score summary
- Weak concepts identification

### Roadmap
Visual journey map showing:
- Learning milestones
- Progress tracking
- Topic organization

### Analytics
Charts and insights for:
- Time spent per topic
- Quiz score trends
- Learning streaks

## Mock Data

All data is mocked - no backend required. Mock data includes:
- 8 sample videos
- 4 quizzes
- 5 roadmap steps
- Sample analytics

## License

MIT
