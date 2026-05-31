<template>
  <div class="question-form">
    <div class="page-header">
      <h2>{{ isEdit ? '编辑题目' : '添加题目' }}</h2>
      <el-button @click="$router.back()">返回</el-button>
    </div>

    <el-card>
      <el-form :model="form" label-width="100px" size="large">
        <el-form-item label="题型" required>
          <el-select v-model="form.question_type" placeholder="请选择题型">
            <el-option v-for="(label, key) in QUESTION_TYPE_LABELS" :key="key" :label="label" :value="key" />
          </el-select>
        </el-form-item>

        <el-form-item label="题目内容" required>
          <el-input v-model="form.content" type="textarea" :rows="4" placeholder="请输入题目内容" />
        </el-form-item>

        <el-form-item v-if="hasOptions" label="选项">
          <div v-for="(opt, idx) in form.options" :key="idx" class="option-row">
            <el-input v-model="opt.label" class="option-label" placeholder="标签" />
            <el-input v-model="opt.text" class="option-text" placeholder="选项内容" />
            <el-button type="danger" circle size="small" @click="removeOption(idx)">-</el-button>
          </div>
          <el-button type="primary" size="small" @click="addOption">添加选项</el-button>
        </el-form-item>

        <el-form-item label="正确答案" required>
          <el-input v-model="form.answer" placeholder="请输入正确答案" />
        </el-form-item>

        <el-form-item label="难度">
          <el-rate v-model="form.difficulty" :max="5" show-text :texts="['极易', '容易', '中等', '较难', '极难']" />
        </el-form-item>

        <el-form-item label="分值" required>
          <el-input-number v-model="form.score" :min="0.5" :step="0.5" />
        </el-form-item>

        <el-form-item label="知识点">
          <el-select v-model="form.knowledge_point_ids" multiple placeholder="选择知识点">
            <el-option v-for="kp in knowledgePoints" :key="kp.id" :label="kp.name" :value="kp.id" />
          </el-select>
        </el-form-item>

        <el-form-item label="解析">
          <el-input v-model="form.explanation" type="textarea" :rows="2" placeholder="答案解析（选填）" />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="submitting">
            {{ isEdit ? '保存修改' : '创建题目' }}
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { QUESTION_TYPE_LABELS } from '@/types'
import type { KnowledgePoint } from '@/types'
import { fetchQuestion, createQuestion, updateQuestion, fetchKnowledgePoints } from '@/api/questions'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const isEdit = computed(() => !!route.params.id)
const submitting = ref(false)
const knowledgePoints = ref<KnowledgePoint[]>([])

const form = reactive({
  question_type: 'single_choice',
  content: '',
  options: [
    { label: 'A', text: '' },
    { label: 'B', text: '' },
    { label: 'C', text: '' },
    { label: 'D', text: '' },
  ],
  answer: '',
  difficulty: 3,
  score: 2,
  explanation: '',
  knowledge_point_ids: [] as number[],
})

const hasOptions = computed(() =>
  ['single_choice', 'multiple_choice'].includes(form.question_type)
)

function addOption() {
  const nextLabel = String.fromCharCode(65 + form.options.length)
  form.options.push({ label: nextLabel, text: '' })
}

function removeOption(idx: number) {
  form.options.splice(idx, 1)
}

async function handleSubmit() {
  if (!form.content || !form.answer) {
    ElMessage.warning('请填写必填项')
    return
  }
  submitting.value = true
  try {
    const payload = {
      ...form,
      options: hasOptions.value ? form.options : null,
    }
    if (isEdit.value) {
      await updateQuestion(Number(route.params.id), payload)
      ElMessage.success('修改成功')
    } else {
      await createQuestion(payload)
      ElMessage.success('创建成功')
    }
    router.push('/questions')
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '操作失败')
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  const { data } = await fetchKnowledgePoints()
  knowledgePoints.value = data

  if (isEdit.value) {
    const { data: q } = await fetchQuestion(Number(route.params.id))
    form.question_type = q.question_type
    form.content = q.content
    form.options = q.options || [{ label: 'A', text: '' }, { label: 'B', text: '' }]
    form.answer = q.answer
    form.difficulty = q.difficulty
    form.score = q.score
    form.explanation = q.explanation
    form.knowledge_point_ids = q.knowledge_points.map(kp => kp.id)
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
.option-row {
  display: flex;
  gap: 8px;
  margin-bottom: 8px;
  align-items: center;
}
.option-label {
  width: 60px;
}
.option-text {
  flex: 1;
}
</style>
