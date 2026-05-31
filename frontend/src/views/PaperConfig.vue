<template>
  <div class="paper-config">
    <h2>智能组卷</h2>

    <el-card class="config-section">
      <template #header><span>基本信息</span></template>
      <el-form :model="params" label-width="120px">
        <el-form-item label="试卷标题">
          <el-input v-model="params.title" placeholder="请输入试卷标题" />
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="config-section">
      <template #header>
        <div class="section-header">
          <span>题型配置</span>
          <el-tag :type="totalScore === 100 ? 'success' : 'danger'" size="large">
            总分: {{ totalScore }}分 {{ totalScore === 100 ? '✓' : '(需要100分)' }}
          </el-tag>
        </div>
      </template>
      <el-table :data="typeRows" border>
        <el-table-column label="题型" width="120">
          <template #default="{ row }">{{ QUESTION_TYPE_LABELS[row.key] }}</template>
        </el-table-column>
        <el-table-column label="数量" width="150">
          <template #default="{ row }">
            <el-input-number v-model="row.count" :min="0" :max="50" size="small" @change="syncTypes" />
          </template>
        </el-table-column>
        <el-table-column label="每题分值" width="150">
          <template #default="{ row }">
            <el-input-number v-model="row.score_each" :min="0.5" :step="0.5" size="small" @change="syncTypes" />
          </template>
        </el-table-column>
        <el-table-column label="小计">
          <template #default="{ row }">{{ (row.count * row.score_each).toFixed(1) }}分</template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card class="config-section">
      <template #header><span>难度分布</span></template>
      <el-form label-width="120px">
        <el-form-item label="简单 (难度1-2)">
          <el-slider v-model="diffEasy" :max="100" :format-tooltip="(v: number) => v + '%'" @change="syncDiff" />
        </el-form-item>
        <el-form-item label="中等 (难度3)">
          <el-slider v-model="diffMedium" :max="100" :format-tooltip="(v: number) => v + '%'" @change="syncDiff" />
        </el-form-item>
        <el-form-item label="困难 (难度4-5)">
          <el-slider v-model="diffHard" :max="100" :format-tooltip="(v: number) => v + '%'" @change="syncDiff" />
        </el-form-item>
        <el-form-item>
          <el-tag :type="diffSum === 100 ? 'success' : 'warning'">
            合计: {{ diffSum }}% {{ diffSum === 100 ? '✓' : '(需要100%)' }}
          </el-tag>
        </el-form-item>
        <el-form-item label="容差">
          <el-slider v-model="tolerancePercent" :min="0" :max="50" :format-tooltip="(v: number) => v + '%'" />
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="config-section">
      <template #header><span>知识点覆盖</span></template>
      <el-form label-width="120px">
        <el-form-item label="要求知识点">
          <el-select v-model="params.knowledge_point_ids" multiple filterable placeholder="选择需覆盖的知识点">
            <el-option v-for="kp in knowledgePoints" :key="kp.id" :label="kp.name" :value="kp.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="最低覆盖率">
          <el-slider v-model="coveragePercent" :min="0" :max="100" :format-tooltip="(v: number) => v + '%'" />
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="config-section">
      <template #header><span>重复率控制</span></template>
      <el-form label-width="120px">
        <el-form-item label="最大重复率">
          <el-slider v-model="params.max_overlap_percent" :min="0" :max="100" :format-tooltip="(v: number) => v + '%'" />
        </el-form-item>
        <el-form-item label="对比试卷">
          <el-select v-model="params.compare_paper_ids" multiple placeholder="选择历史试卷进行对比">
            <el-option v-for="p in historyPapers" :key="p.id" :label="p.title" :value="p.id" />
          </el-select>
        </el-form-item>
      </el-form>
    </el-card>

    <div class="action-bar">
      <el-button type="primary" size="large" @click="handleGenerate" :loading="generating"
        :disabled="totalScore !== 100 || diffSum !== 100">
        生成试卷
      </el-button>
    </div>

    <el-dialog v-model="showError" title="无法生成试卷" width="500px">
      <el-alert v-for="(v, idx) in violations" :key="idx" :title="v.message" type="error" :closable="false"
        show-icon class="violation-alert" />
      <div v-if="suggestions.length" class="suggestions">
        <h4>建议：</h4>
        <ul>
          <li v-for="(s, idx) in suggestions" :key="idx">{{ s }}</li>
        </ul>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { QUESTION_TYPE_LABELS } from '@/types'
import type { KnowledgePoint, PaperListItem, Violation, GenerationParams } from '@/types'
import { fetchKnowledgePoints } from '@/api/questions'
import { generatePaper, fetchPapers } from '@/api/papers'
import { ElMessage } from 'element-plus'

const router = useRouter()
const generating = ref(false)
const showError = ref(false)
const violations = ref<Violation[]>([])
const suggestions = ref<string[]>([])
const knowledgePoints = ref<KnowledgePoint[]>([])
const historyPapers = ref<PaperListItem[]>([])

const typeRows = reactive([
  { key: 'single_choice', count: 20, score_each: 2.0 },
  { key: 'multiple_choice', count: 5, score_each: 4.0 },
  { key: 'true_false', count: 10, score_each: 1.0 },
  { key: 'fill_blank', count: 5, score_each: 2.0 },
  { key: 'short_answer', count: 2, score_each: 10.0 },
])

const diffEasy = ref(30)
const diffMedium = ref(40)
const diffHard = ref(30)
const tolerancePercent = ref(5)
const coveragePercent = ref(80)
const diffSum = computed(() => diffEasy.value + diffMedium.value + diffHard.value)

const params = reactive<GenerationParams>({
  title: '',
  type_distribution: {},
  difficulty_distribution: { easy: 0.3, medium: 0.4, hard: 0.3 },
  difficulty_tolerance: 0.05,
  knowledge_point_ids: [],
  coverage_min_ratio: 0.8,
  max_overlap_percent: 20,
  compare_paper_ids: [],
})

const totalScore = computed(() =>
  typeRows.reduce((sum, r) => sum + r.count * r.score_each, 0)
)

function syncTypes() {
  const td: Record<string, { count: number; score_each: number }> = {}
  for (const r of typeRows) {
    td[r.key] = { count: r.count, score_each: r.score_each }
  }
  params.type_distribution = td
}

function syncDiff() {
  params.difficulty_distribution = {
    easy: diffEasy.value / 100,
    medium: diffMedium.value / 100,
    hard: diffHard.value / 100,
  }
  params.difficulty_tolerance = tolerancePercent.value / 100
  params.coverage_min_ratio = coveragePercent.value / 100
}

async function handleGenerate() {
  syncTypes()
  syncDiff()
  if (totalScore.value !== 100) {
    ElMessage.warning('题型分值总分必须为100')
    return
  }
  generating.value = true
  try {
    const { data } = await generatePaper(params)
    if (!data.feasible) {
      violations.value = data.violations
      suggestions.value = data.suggestions
      showError.value = true
    } else if (data.paper) {
      ElMessage.success('试卷生成成功！')
      router.push(`/papers/${data.paper.id}`)
    }
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '生成失败')
  } finally {
    generating.value = false
  }
}

onMounted(async () => {
  syncTypes()
  const [kpRes, paperRes] = await Promise.all([fetchKnowledgePoints(), fetchPapers()])
  knowledgePoints.value = kpRes.data
  historyPapers.value = paperRes.data
})
</script>

<style scoped>
.config-section {
  margin-bottom: 16px;
}
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.action-bar {
  text-align: center;
  margin: 24px 0;
}
.violation-alert {
  margin-bottom: 8px;
}
.suggestions {
  margin-top: 16px;
}
.suggestions ul {
  padding-left: 20px;
}
</style>
