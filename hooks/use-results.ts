// SWR-backed localStorage store for analysis results.

"use client"

import useSWR from "swr"
import type { AnalysisResult } from "@/types/analysis"

const STORE_KEY = "meeting-brain:results"

function readStore(): AnalysisResult[] {
  if (typeof window === "undefined") return []
  try {
    const raw = localStorage.getItem(STORE_KEY)
    return raw ? (JSON.parse(raw) as AnalysisResult[]) : []
  } catch {
    return []
  }
}

function writeStore(results: AnalysisResult[]) {
  if (typeof window === "undefined") return
  localStorage.setItem(STORE_KEY, JSON.stringify(results))
}

export function useResults() {
  const { data, mutate } = useSWR<AnalysisResult[]>(STORE_KEY, () => Promise.resolve(readStore()), { fallbackData: [] })

  const addResult = (r: AnalysisResult) => {
    const next = [r, ...(data || [])]
    writeStore(next)
    mutate(next, false)
  }

  const removeResult = (id: string) => {
    const next = (data || []).filter((r) => r.id !== id)
    writeStore(next)
    mutate(next, false)
  }

  return { results: data || [], addResult, removeResult }
}

export function useResult(id: string | undefined) {
  const key = id ? `${STORE_KEY}:${id}` : null
  const { data, mutate } = useSWR<AnalysisResult | undefined>(
    key,
    () => {
      if (!id) return Promise.resolve(undefined)
      const list = readStore()
      return Promise.resolve(list.find((r) => r.id === id))
    },
    { revalidateOnFocus: false },
  )

  const upsert = (r: AnalysisResult) => {
    const list = readStore()
    const idx = list.findIndex((x) => x.id === r.id)
    if (idx >= 0) list[idx] = r
    else list.unshift(r)
    writeStore(list)
    mutate(r, false)
  }

  return { result: data, upsert }
}
