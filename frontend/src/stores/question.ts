import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Question, KnowledgePoint } from '@/types'
import { fetchQuestions, fetchKnowledgePoints } from '@/api/questions'

export const useQuestionStore = defineStore('question', () => {
  const questions = ref<Question[]>([])
  const knowledgePoints = ref<KnowledgePoint[]>([])
  const loading = ref(false)

  async function loadQuestions(params?: Record<string, any>) {
    loading.value = true
    try {
      const { data } = await fetchQuestions(params)
      questions.value = data
    } finally {
      loading.value = false
    }
  }

  async function loadKnowledgePoints() {
    const { data } = await fetchKnowledgePoints()
    knowledgePoints.value = data
  }

  return { questions, knowledgePoints, loading, loadQuestions, loadKnowledgePoints }
})
