import { useMutation, useQuery } from '@tanstack/react-query'
import { quizService } from '../services/quizService'

export const useQuiz = (videoId: string) => {
  const quizQuery = useQuery({
    queryKey: ['quiz', videoId],
    queryFn: () => quizService.getQuiz(videoId),
  })

  const submitQuizMutation = useMutation({
    mutationFn: quizService.submitQuiz,
  })

  return {
    quizQuery,
    submitQuizMutation,
  }
}
