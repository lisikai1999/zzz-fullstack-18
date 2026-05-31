<template>
  <el-card class="stats-bar">
    <el-row :gutter="20">
      <el-col :span="4">
        <div class="stat-item">
          <div class="stat-value">{{ paper.total_score }}</div>
          <div class="stat-label">总分</div>
        </div>
      </el-col>
      <el-col :span="4">
        <div class="stat-item">
          <div class="stat-value">{{ paper.questions.length }}</div>
          <div class="stat-label">题目数</div>
        </div>
      </el-col>
      <el-col :span="4">
        <div class="stat-item">
          <div class="stat-value">{{ paper.avg_difficulty?.toFixed(2) || '-' }}</div>
          <div class="stat-label">平均难度</div>
        </div>
      </el-col>
      <el-col :span="4">
        <div class="stat-item">
          <div class="stat-value">{{ paper.discrimination?.toFixed(3) || '-' }}</div>
          <div class="stat-label">区分度</div>
        </div>
      </el-col>
      <el-col :span="4">
        <div class="stat-item">
          <div class="stat-value" :class="{ 'text-success': diffOk }">
            {{ easyPct }}% / {{ medPct }}% / {{ hardPct }}%
          </div>
          <div class="stat-label">易/中/难</div>
        </div>
      </el-col>
      <el-col :span="4">
        <div class="stat-item">
          <div class="stat-value">
            {{ paper.constraint_satisfaction?.coverage_ratio !== undefined
              ? (paper.constraint_satisfaction.coverage_ratio * 100).toFixed(0) + '%' : '-' }}
          </div>
          <div class="stat-label">知识点覆盖</div>
        </div>
      </el-col>
    </el-row>
  </el-card>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Paper } from '@/types'

const props = defineProps<{ paper: Paper }>()

const total = computed(() => props.paper.questions.length)
const easyPct = computed(() =>
  total.value ? Math.round(props.paper.questions.filter(q => q.difficulty <= 2).length / total.value * 100) : 0
)
const medPct = computed(() =>
  total.value ? Math.round(props.paper.questions.filter(q => q.difficulty === 3).length / total.value * 100) : 0
)
const hardPct = computed(() =>
  total.value ? Math.round(props.paper.questions.filter(q => q.difficulty >= 4).length / total.value * 100) : 0
)
const diffOk = computed(() => props.paper.constraint_satisfaction?.difficulty_distribution_satisfied ?? false)
</script>

<style scoped>
.stats-bar {
  margin-bottom: 20px;
}
.stat-item {
  text-align: center;
}
.stat-value {
  font-size: 20px;
  font-weight: bold;
  color: #303133;
}
.stat-label {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}
.text-success {
  color: #67c23a;
}
</style>
