import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Paper, PaperListItem } from '@/types'
import { fetchPapers, fetchPaper } from '@/api/papers'

export const usePaperStore = defineStore('paper', () => {
  const papers = ref<PaperListItem[]>([])
  const currentPaper = ref<Paper | null>(null)
  const loading = ref(false)

  async function loadPapers() {
    loading.value = true
    try {
      const { data } = await fetchPapers()
      papers.value = data
    } finally {
      loading.value = false
    }
  }

  async function loadPaper(id: number) {
    loading.value = true
    try {
      const { data } = await fetchPaper(id)
      currentPaper.value = data
    } finally {
      loading.value = false
    }
  }

  return { papers, currentPaper, loading, loadPapers, loadPaper }
})
