export interface KnowledgePoint {
  id: number
  name: string
  description: string
  created_at: string
}

export interface Question {
  id: number
  question_type: string
  content: string
  options: { label: string; text: string }[] | null
  answer: string
  difficulty: number
  score: number
  explanation: string
  knowledge_points: KnowledgePoint[]
  created_at: string
  updated_at: string | null
}

export interface TypeSpec {
  count: number
  score_each: number
}

export interface DifficultyDistribution {
  easy: number
  medium: number
  hard: number
}

export interface GenerationParams {
  title: string
  type_distribution: Record<string, TypeSpec>
  difficulty_distribution: DifficultyDistribution
  difficulty_tolerance: number
  knowledge_point_ids: number[]
  coverage_min_ratio: number
  max_overlap_percent: number
  compare_paper_ids: number[]
}

export interface PaperQuestion {
  id: number
  question_id: number
  sequence: number
  assigned_score: number
  question_type: string
  content: string
  options: { label: string; text: string }[] | null
  answer: string
  difficulty: number
  knowledge_points: string[]
}

export interface ConstraintSatisfaction {
  score_satisfied: boolean
  type_count_satisfied: boolean
  difficulty_distribution_satisfied: boolean
  coverage_ratio: number
  overlap_percent: number
}

export interface Paper {
  id: number
  title: string
  total_score: number
  avg_difficulty: number | null
  discrimination: number | null
  questions: PaperQuestion[]
  constraint_satisfaction: ConstraintSatisfaction | null
  created_at: string
}

export interface PaperListItem {
  id: number
  title: string
  total_score: number
  avg_difficulty: number | null
  discrimination: number | null
  question_count: number
  created_at: string
}

export interface Violation {
  constraint: string
  message: string
}

export interface GenerationResult {
  feasible: boolean
  paper: Paper | null
  violations: Violation[]
  suggestions: string[]
}

export const QUESTION_TYPE_LABELS: Record<string, string> = {
  single_choice: '单选题',
  multiple_choice: '多选题',
  true_false: '判断题',
  fill_blank: '填空题',
  short_answer: '简答题',
}

export const DIFFICULTY_LABELS: Record<number, string> = {
  1: '极易',
  2: '容易',
  3: '中等',
  4: '较难',
  5: '极难',
}
