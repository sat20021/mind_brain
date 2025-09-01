// Lightweight mock "AI" generators for demo purposes.

import type { AnalysisResult, Priority, ActionItem } from "@/types/analysis"

function idFrom(seed: string) {
  // Quick stable-ish id from seed
  const hash = Array.from(seed).reduce((acc, c) => (acc << 5) - acc + c.charCodeAt(0), 0)
  return Math.abs(hash).toString(36)
}

function pick<T>(arr: T[], n: number) {
  return arr.slice(0, Math.max(1, Math.min(n, arr.length)))
}

function toTitle(seed: string) {
  const base = seed
    .replace(/\.[a-z0-9]+$/i, "")
    .replace(/[-_]/g, " ")
    .trim()
  return base.length ? base[0].toUpperCase() + base.slice(1) : "Meeting"
}

function extractParticipants(text: string): string[] {
  const candidates = Array.from(new Set(text.match(/\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)?\b/g) || []))
  const filtered = candidates.filter((w) => !["We", "I", "The", "And", "But", "So"].includes(w))
  return pick(filtered, 5)
}

function splitKeyPoints(text: string): string[] {
  const sentences = text
    .split(/[.!?]\s+/)
    .map((s) => s.trim())
    .filter(Boolean)
  if (sentences.length >= 3) return pick(sentences, 5)
  // fallback
  return ["Reviewed agenda and objectives", "Discussed progress and blockers", "Outlined next steps and owners"]
}

function randomPriority(i: number): Priority {
  return (["High", "Medium", "Low"] as Priority[])[i % 3]
}

function buildActionItems(base: string[], participants: string[], seed: string): ActionItem[] {
  const items = base.slice(0, 5).map((line, i) => {
    const who = participants[i % Math.max(1, participants.length)]
    const prio = randomPriority(i + seed.length)
    const due = new Date(Date.now() + (i + 1) * 86400000).toISOString().slice(0, 10)
    return {
      id: `${i}-${seed}`,
      task: line.replace(/^[-•\s]*/, "") || `Follow up on: ${i + 1}`,
      assignee: who,
      priority: prio,
      dueDate: due,
    }
  })
  return items
}

function countByPriority(items: ActionItem[]): Record<Priority, number> {
  return {
    High: items.filter((i) => i.priority === "High").length,
    Medium: items.filter((i) => i.priority === "Medium").length,
    Low: items.filter((i) => i.priority === "Low").length,
  }
}

export function generateFromTranscript(transcript: string, opts?: { title?: string }): AnalysisResult {
  const seed = transcript.slice(0, 128) || "transcript"
  const id = idFrom(seed + Date.now().toString())
  const title = opts?.title || toTitle("Transcript Session")
  const participants = extractParticipants(transcript)
  const keyPoints = splitKeyPoints(transcript)
  const actionItems = buildActionItems(
    keyPoints.map((k) => `- ${k}`),
    participants,
    id,
  )
  const summary = keyPoints.slice(0, 2).join(". ") + "."
  const priorityCounts = countByPriority(actionItems)

  return {
    id,
    title,
    sourceType: "text",
    createdAt: new Date().toISOString(),
    summary,
    keyPoints,
    actionItems,
    participants,
    durationMinutes: Math.min(90, Math.max(10, Math.round(transcript.length / 60))),
    priorityCounts,
  }
}

export function generateFromAudioMeta(fileName: string, size: number, audioUrl?: string): AnalysisResult {
  const id = idFrom(fileName + size + Date.now().toString())
  const title = toTitle(fileName)
  const fauxTranscript = `Meeting ${title} covered roadmap, blockers, and next steps. Action items assigned and priorities set.`
  const participants = ["Alex Johnson", "Sam Lee", "Jordan Kim", "Taylor Cruz"]
  const keyPoints = [
    "Roadmap reviewed with upcoming milestones",
    "Key blockers identified with owners",
    "Budget alignment and resource allocation",
    "Customer feedback integrated into priorities",
    "Next steps with dates agreed",
  ]
  const actionItems = buildActionItems(
    keyPoints.map((k) => `- ${k}`),
    participants,
    id,
  )
  const summary = "Team reviewed roadmap, addressed blockers, and agreed on next steps with owners."
  const priorityCounts = countByPriority(actionItems)

  return {
    id,
    title,
    sourceType: "audio",
    fileName,
    audioUrl,
    createdAt: new Date().toISOString(),
    summary,
    keyPoints,
    actionItems,
    participants,
    durationMinutes: Math.min(120, Math.max(15, Math.round(size / (1024 * 64)) + 30)),
    priorityCounts,
  }
}
