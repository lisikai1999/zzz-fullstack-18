<template>
  <el-dialog :model-value="visible" @update:model-value="$emit('update:visible', $event)"
    title="替换题目" width="700px">
    <div v-if="currentQuestion" class="current-question">
      <h4>当前题目：</h4>
      <p>{{ currentQuestion.content }}</p>
      <el-tag size="small">难度{{ currentQuestion.difficulty }}</el-tag>
      <el-tag size="small" type="info">{{ currentQuestion.assigned_score }}分</el-tag>
    </div>

    <el-divider />

    <div class="impact-preview" v-if="selectedCandidate">
      <h4>替换影响预览：</h4>
      <el-row :gutter="16">
        <el-col :span="12">
          <div class="impact-item">
            <span>平均难度：</span>
            <span>{{ currentAvgDiff.toFixed(2) }} → {{ newAvgDiff.toFixed(2) }}</span>
            <el-tag :type="diffChange > 0 ? 'danger' : diffChange < 0 ? 'success' : 'info'" size="small">
              {{ diffChange > 0 ? '+' : '' }}{{ diffChange.toFixed(2) }}
            </el-tag>
          </div>
        </el-col>
        <el-col :span="12">
          <div class="impact-item">
            <span>难度分布：</span>
            <span>{{ currentDistStr }} → {{ newDistStr }}</span>
          </div>
        </el-col>
      </el-row>
    </div>

    <el-divider v-if="selectedCandidate" />

    <h4>候选题目：</h4>
    <el-table :data="candidates" v-loading="loadingCandidates" max-height="300"
      highlight-current-row @current-change="handleSelect">
      <el-table-column label="内容" prop="content" show-overflow-tooltip />
      <el-table-column label="难度" width="80">
        <template #default="{ row }">
          <el-rate :model-value="row.difficulty" disabled :max="5" size="small" />
        </template>
      </el-table-column>
      <el-table-column label="分值" prop="score" width="70" />
      <el-table-column label="知识点" width="150">
        <template #default="{ row }">
          <el-tag v-for="kp in row.knowledge_points" :key="kp.id" size="small" type="info">{{ kp.name }}</el-tag>
        </template>
      </el-table-column>
    </el-table>

    <template #footer>
      <el-button @click="$emit('update:visible', false)">取消</el-button>
      <el-button type="primary" :disabled="!selectedCandidate" :loading="swapping" @click="handleSwap">
        确认替换
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import type { PaperQuestion, Question, Paper } from '@/types'
import { fetchCandidates, swapQuestion } from '@/api/papers'
import { ElMessage } from 'element-plus'

const props = defineProps<{
  visible: boolean
  paperId: number
  currentQuestion: PaperQuestion | null
  paperQuestions: PaperQuestion[]
}>()

const emit = defineEmits<{
  'update:visible': [value: boolean]
  swapped: [paper: Paper]
}>()

const candidates = ref<Question[]>([])
const loadingCandidates = ref(false)
const selectedCandidate = ref<Question | null>(null)
const swapping = ref(false)

const currentAvgDiff = computed(() => {
  const qs = props.paperQuestions
  if (!qs.length) return 0
  const totalWeight = qs.reduce((s, q) => s + q.assigned_score, 0)
  return qs.reduce((s, q) => s + q.difficulty * q.assigned_score, 0) / totalWeight
})

const newAvgDiff = computed(() => {
  if (!selectedCandidate.value || !props.currentQuestion) return currentAvgDiff.value
  const qs = props.paperQuestions.map(q =>
    q.question_id === props.currentQuestion!.question_id
      ? { ...q, difficulty: selectedCandidate.value!.difficulty, assigned_score: selectedCandidate.value!.score }
      : q
  )
  const totalWeight = qs.reduce((s, q) => s + q.assigned_score, 0)
  return qs.reduce((s, q) => s + q.difficulty * q.assigned_score, 0) / totalWeight
})

const diffChange = computed(() => newAvgDiff.value - currentAvgDiff.value)

function calcDist(qs: { difficulty: number }[]) {
  const total = qs.length
  if (!total) return { easy: 0, med: 0, hard: 0 }
  return {
    easy: Math.round(qs.filter(q => q.difficulty <= 2).length / total * 100),
    med: Math.round(qs.filter(q => q.difficulty === 3).length / total * 100),
    hard: Math.round(qs.filter(q => q.difficulty >= 4).length / total * 100),
  }
}

const currentDistStr = computed(() => {
  const d = calcDist(props.paperQuestions)
  return `${d.easy}/${d.med}/${d.hard}`
})

const newDistStr = computed(() => {
  if (!selectedCandidate.value || !props.currentQuestion) return currentDistStr.value
  const qs = props.paperQuestions.map(q =>
    q.question_id === props.currentQuestion!.question_id
      ? { ...q, difficulty: selectedCandidate.value!.difficulty }
      : q
  )
  const d = calcDist(qs)
  return `${d.easy}/${d.med}/${d.hard}`
})

function handleSelect(row: Question | null) {
  selectedCandidate.value = row
}

async function handleSwap() {
  if (!selectedCandidate.value || !props.currentQuestion) return
  swapping.value = true
  try {
    const { data } = await swapQuestion(
      props.paperId,
      props.currentQuestion.question_id,
      selectedCandidate.value.id,
    )
    if (data.success && data.paper) {
      ElMessage.success('替换成功')
      emit('swapped', data.paper)
    } else {
      ElMessage.error(data.message || '替换失败')
    }
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '替换失败')
  } finally {
    swapping.value = false
  }
}

watch(() => props.visible, async (val) => {
  if (val && props.currentQuestion) {
    selectedCandidate.value = null
    loadingCandidates.value = true
    try {
      const { data } = await fetchCandidates(props.paperId, props.currentQuestion.question_type)
      candidates.value = data
    } finally {
      loadingCandidates.value = false
    }
  }
})
</script>

<style scoped>
.current-question {
  background: #f5f7fa;
  padding: 12px;
  border-radius: 6px;
}
.current-question p {
  margin: 8px 0;
}
.impact-preview {
  background: #fef0f0;
  padding: 12px;
  border-radius: 6px;
}
.impact-item {
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
