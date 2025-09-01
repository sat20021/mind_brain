// API: process audio upload (mock)

import { NextResponse } from "next/server"
import { generateFromAudioMeta } from "@/lib/mock-ai"

export async function POST(req: Request) {
  try {
    const formData = await req.formData()
    const file = formData.get("file") as File | null
    if (!file) {
      return NextResponse.json({ error: "Missing file" }, { status: 400 })
    }

    // On server we don't have an object URL; client merges its audioUrl if present.
    const result = generateFromAudioMeta(file.name, file.size)
    return NextResponse.json({ result })
  } catch (e) {
    return NextResponse.json({ error: "Invalid request" }, { status: 400 })
  }
}
