import api from './index'
import type { GenerationParams, GenerationResult, Paper, PaperListItem, Question } from '@/types'

export function generatePaper(params: GenerationParams) {
  return api.post<GenerationResult>('/papers/generate', params)
}

export function fetchPapers() {
  return api.get<PaperListItem[]>('/papers')
}

export function fetchPaper(id: number) {
  return api.get<Paper>(`/papers/${id}`)
}

export function deletePaper(id: number) {
  return api.delete(`/papers/${id}`)
}

export function swapQuestion(paperId: number, oldQuestionId: number, newQuestionId: number) {
  return api.post<{ success: boolean; paper: Paper; message: string }>(`/papers/${paperId}/swap`, {
    old_question_id: oldQuestionId,
    new_question_id: newQuestionId,
  })
}

export function fetchCandidates(paperId: number, questionType: string) {
  return api.get<Question[]>(`/papers/${paperId}/candidates`, {
    params: { question_type: questionType },
  })
}
