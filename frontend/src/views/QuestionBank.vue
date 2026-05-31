<template>
  <div class="question-bank">
    <div class="page-header">
      <h2>题库管理</h2>
      <el-button type="primary" @click="$router.push('/questions/new')">添加题目</el-button>
    </div>

    <el-card class="filter-card">
      <el-form inline>
        <el-form-item label="题型">
          <el-select v-model="filters.question_type" clearable placeholder="全部" @change="loadData">
            <el-option v-for="(label, key) in QUESTION_TYPE_LABELS" :key="key" :label="label" :value="key" />
          </el-select>
        </el-form-item>
        <el-form-item label="难度">
          <el-select v-model="filters.difficulty" clearable placeholder="全部" @change="loadData">
            <el-option v-for="i in 5" :key="i" :label="DIFFICULTY_LABELS[i]" :value="i" />
          </el-select>
        </el-form-item>
        <el-form-item label="知识点">
          <el-select v-model="filters.knowledge_point_id" clearable placeholder="全部" @change="loadData">
            <el-option v-for="kp in store.knowledgePoints" :key="kp.id" :label="kp.name" :value="kp.id" />
          </el-select>
        </el-form-item>
      </el-form>
    </el-card>

    <el-table :data="store.questions" v-loading="store.loading" stripe class="question-table">
      <el-table-column label="ID" prop="id" width="60" />
      <el-table-column label="题型" width="100">
        <template #default="{ row }">
          <el-tag size="small">{{ QUESTION_TYPE_LABELS[row.question_type] }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="题目内容" prop="content" show-overflow-tooltip />
      <el-table-column label="难度" width="80">
        <template #default="{ row }">
          <el-rate :model-value="row.difficulty" disabled :max="5" size="small" />
        </template>
      </el-table-column>
      <el-table-column label="分值" prop="score" width="70" />
      <el-table-column label="知识点" width="200">
        <template #default="{ row }">
          <el-tag v-for="kp in row.knowledge_points" :key="kp.id" size="small" type="info" class="kp-tag">
            {{ kp.name }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="$router.push(`/questions/${row.id}/edit`)">编辑</el-button>
          <el-popconfirm title="确定删除该题目?" @confirm="handleDelete(row.id)">
            <template #reference>
              <el-button size="small" type="danger">删除</el-button>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive } from 'vue'
import { useQuestionStore } from '@/stores/question'
import { deleteQuestion } from '@/api/questions'
import { QUESTION_TYPE_LABELS, DIFFICULTY_LABELS } from '@/types'
import { ElMessage } from 'element-plus'

const store = useQuestionStore()
const filters = reactive<Record<string, any>>({
  question_type: undefined,
  difficulty: undefined,
  knowledge_point_id: undefined,
})

function loadData() {
  const params: Record<string, any> = {}
  if (filters.question_type) params.question_type = filters.question_type
  if (filters.difficulty) params.difficulty = filters.difficulty
  if (filters.knowledge_point_id) params.knowledge_point_id = filters.knowledge_point_id
  store.loadQuestions(params)
}

async function handleDelete(id: number) {
  await deleteQuestion(id)
  ElMessage.success('删除成功')
  loadData()
}

onMounted(() => {
  loadData()
  store.loadKnowledgePoints()
})
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.filter-card {
  margin-bottom: 16px;
}
.kp-tag {
  margin: 2px;
}
.question-table {
  width: 100%;
}
</style>
