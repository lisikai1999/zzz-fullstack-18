import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/questions' },
    { path: '/questions', component: () => import('@/views/QuestionBank.vue') },
    { path: '/questions/new', component: () => import('@/views/QuestionForm.vue') },
    { path: '/questions/:id/edit', component: () => import('@/views/QuestionForm.vue') },
    { path: '/papers/generate', component: () => import('@/views/PaperConfig.vue') },
    { path: '/papers', component: () => import('@/views/PaperHistory.vue') },
    { path: '/papers/:id', component: () => import('@/views/PaperPreview.vue') },
  ],
})

export default router
