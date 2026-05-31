import api from './index'
import type { Question, KnowledgePoint } from '@/types'

export function fetchQuestions(params?: Record<string, any>) {
  return api.get<Question[]>('/questions', { params })
}

export function fetchQuestion(id: number) {
  return api.get<Question>(`/questions/${id}`)
}

export function createQuestion(data: any) {
  return api.post<Question>('/questions', data)
}

export function updateQuestion(id: number, data: any) {
  return api.put<Question>(`/questions/${id}`, data)
}

export function deleteQuestion(id: number) {
  return api.delete(`/questions/${id}`)
}

export function fetchKnowledgePoints() {
  return api.get<KnowledgePoint[]>('/knowledge-points')
}

export function createKnowledgePoint(data: { name: string; description?: string }) {
  return api.post<KnowledgePoint>('/knowledge-points', data)
}

export function deleteKnowledgePoint(id: number) {
  return api.delete(`/knowledge-points/${id}`)
}
