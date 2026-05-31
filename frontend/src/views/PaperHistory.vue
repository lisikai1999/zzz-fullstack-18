<template>
  <div class="paper-history">
    <h2>历史试卷</h2>
    <el-table :data="papers" v-loading="loading" stripe>
      <el-table-column label="ID" prop="id" width="60" />
      <el-table-column label="标题" prop="title" />
      <el-table-column label="总分" prop="total_score" width="80" />
      <el-table-column label="题目数" prop="question_count" width="80" />
      <el-table-column label="平均难度" width="100">
        <template #default="{ row }">{{ row.avg_difficulty?.toFixed(2) || '-' }}</template>
      </el-table-column>
      <el-table-column label="区分度" width="100">
        <template #default="{ row }">{{ row.discrimination?.toFixed(3) || '-' }}</template>
      </el-table-column>
      <el-table-column label="生成时间" width="180">
        <template #default="{ row }">{{ new Date(row.created_at).toLocaleString() }}</template>
      </el-table-column>
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button size="small" type="primary" @click="$router.push(`/papers/${row.id}`)">查看</el-button>
          <el-popconfirm title="确定删除该试卷?" @confirm="handleDelete(row.id)">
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
import { ref, onMounted } from 'vue'
import type { PaperListItem } from '@/types'
import { fetchPapers, deletePaper } from '@/api/papers'
import { ElMessage } from 'element-plus'

const papers = ref<PaperListItem[]>([])
const loading = ref(false)

async function loadData() {
  loading.value = true
  try {
    const { data } = await fetchPapers()
    papers.value = data
  } finally {
    loading.value = false
  }
}

async function handleDelete(id: number) {
  await deletePaper(id)
  ElMessage.success('删除成功')
  loadData()
}

onMounted(loadData)
</script>
