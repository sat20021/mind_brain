"use client"

import useSWR from "swr"
import type { AnalysisResult } from "@/types/analysis"

const KEY = "mb:history"

const fetcher = async (): Promise<AnalysisResult[]> => {
  if (typeof window === "undefined") return []
  try {
    const raw = window.localStorage.getItem(KEY)
    return raw ? (JSON.parse(raw) as AnalysisResult[]) : []
  } catch {
    return []
  }
}

export function useHistory() {
  const { data, mutate, isLoading } = useSWR<AnalysisResult[]>(KEY, fetcher)

  const add = async (item: AnalysisResult) => {
    const next = [item, ...(data || [])]
    if (typeof window !== "undefined") {
      window.localStorage.setItem(KEY, JSON.stringify(next))
    }
    await mutate(next, { revalidate: false })
    return item
  }

  const remove = async (id: string) => {
    const next = (data || []).filter((x) => x.id !== id)
    if (typeof window !== "undefined") {
      window.localStorage.setItem(KEY, JSON.stringify(next))
    }
    await mutate(next, { revalidate: false })
  }

  const clear = async () => {
    if (typeof window !== "undefined") {
      window.localStorage.removeItem(KEY)
    }
    await mutate([], { revalidate: false })
  }

  const get = (id: string) => (data || []).find((x) => x.id === id)

  return { items: data || [], isLoading, add, remove, clear, get }
}
