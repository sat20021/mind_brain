// Types for analysis result structures

export type Priority = "High" | "Medium" | "Low"

export interface ActionItem {
  id: string
  task: string
  assignee?: string
  priority: Priority
  dueDate?: string
}

export interface AnalysisResult {
  id: string
  title: string
  sourceType: "audio" | "text"
  fileName?: string
  audioUrl?: string
  createdAt: string

  summary: string
  keyPoints: string[]
  actionItems: ActionItem[]
  participants: string[]
  durationMinutes?: number

  // Aggregates for charts
  priorityCounts: Record<Priority, number>
}
