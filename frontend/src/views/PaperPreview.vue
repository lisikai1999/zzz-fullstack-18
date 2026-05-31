<template>
  <div class="paper-preview" v-loading="loading">
    <div class="page-header">
      <h2>{{ paper?.title || '试卷预览' }}</h2>
      <el-button @click="$router.push('/papers')">返回列表</el-button>
    </div>

    <StatsBar v-if="paper" :paper="paper" />

    <div v-if="paper" class="question-sections">
      <div v-for="(questions, type) in groupedQuestions" :key="type" class="type-section">
        <h3>{{ QUESTION_TYPE_LABELS[type] }}（共{{ questions.length }}题）</h3>
        <div v-for="q in questions" :key="q.id" class="question-item">
          <div class="question-header">
            <span class="question-seq">{{ q.sequence }}.</span>
            <span class="question-content">{{ q.content }}</span>
            <div class="question-meta">
              <el-tag size="small" :type="difficultyTagType(q.difficulty)">
                难度{{ q.difficulty }}
              </el-tag>
              <el-tag size="small" type="info">{{ q.assigned_score }}分</el-tag>
              <el-button size="small" type="warning" @click="openSwap(q)">替换</el-button>
            </div>
          </div>
          <div v-if="q.options" class="question-options">
            <div v-for="opt in q.options" :key="opt.label" class="option-item">
              {{ opt.label }}. {{ opt.text }}
            </div>
          </div>
          <div class="question-answer">
            <span class="answer-label">答案：</span>{{ q.answer }}
          </div>
          <div v-if="q.knowledge_points.length" class="question-kps">
            <el-tag v-for="kp in q.knowledge_points" :key="kp" size="small" type="info">{{ kp }}</el-tag>
          </div>
        </div>
      </div>
    </div>

    <SwapDialog
      v-if="paper"
      v-model:visible="swapVisible"
      :paper-id="paper.id"
      :current-question="swapTarget"
      :paper-questions="paper.questions"
      @swapped="handleSwapped"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import type { Paper, PaperQuestion } from '@/types'
import { QUESTION_TYPE_LABELS } from '@/types'
import { fetchPaper } from '@/api/papers'
import StatsBar from '@/components/StatsBar.vue'
import SwapDialog from '@/components/SwapDialog.vue'

const route = useRoute()
const paper = ref<Paper | null>(null)
const loading = ref(false)
const swapVisible = ref(false)
const swapTarget = ref<PaperQuestion | null>(null)

const groupedQuestions = computed(() => {
  if (!paper.value) return {}
  const groups: Record<string, PaperQuestion[]> = {}
  for (const q of paper.value.questions) {
    if (!groups[q.question_type]) groups[q.question_type] = []
    groups[q.question_type].push(q)
  }
  return groups
})

function difficultyTagType(d: number) {
  if (d <= 2) return 'success'
  if (d === 3) return 'warning'
  return 'danger'
}

function openSwap(q: PaperQuestion) {
  swapTarget.value = q
  swapVisible.value = true
}

function handleSwapped(updatedPaper: Paper) {
  paper.value = updatedPaper
  swapVisible.value = false
}

onMounted(async () => {
  loading.value = true
  try {
    const { data } = await fetchPaper(Number(route.params.id))
    paper.value = data
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.type-section {
  margin-bottom: 24px;
}
.type-section h3 {
  border-bottom: 2px solid #409eff;
  padding-bottom: 8px;
  margin-bottom: 16px;
}
.question-item {
  background: #fff;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 12px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}
.question-header {
  display: flex;
  align-items: flex-start;
  gap: 8px;
}
.question-seq {
  font-weight: bold;
  min-width: 30px;
}
.question-content {
  flex: 1;
}
.question-meta {
  display: flex;
  gap: 4px;
  align-items: center;
  flex-shrink: 0;
}
.question-options {
  margin: 8px 0 0 38px;
  color: #606266;
}
.option-item {
  margin: 4px 0;
}
.question-answer {
  margin: 8px 0 0 38px;
  color: #67c23a;
  font-size: 13px;
}
.answer-label {
  font-weight: bold;
}
.question-kps {
  margin: 8px 0 0 38px;
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}
</style>
