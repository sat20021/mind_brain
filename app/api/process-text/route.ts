// API: process text transcript (mock)

import { NextResponse } from "next/server"
import { generateFromTranscript } from "@/lib/mock-ai"

export async function POST(req: Request) {
  try {
    const { transcript, title } = await req.json()
    if (!transcript || typeof transcript !== "string") {
      return NextResponse.json({ error: "Missing transcript" }, { status: 400 })
    }
    const result = generateFromTranscript(transcript, { title })
    return NextResponse.json({ result })
  } catch (e) {
    return NextResponse.json({ error: "Invalid request" }, { status: 400 })
  }
}
