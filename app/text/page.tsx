// Text Input Page for transcript processing

"use client"

import React from "react"
import { useRouter } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Textarea } from "@/components/ui/textarea"
import { Input } from "@/components/ui/input"
import { useResults } from "@/hooks/use-results"
import { generateFromTranscript } from "@/lib/mock-ai"
import { motion, Variants } from "framer-motion"

// Animation variants
const containerVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.6,
      ease: "easeOut"
    }
  }
}

const cardVariants = {
  hidden: { opacity: 0, scale: 0.95 },
  visible: {
    opacity: 1,
    scale: 1,
    transition: {
      duration: 0.5,
      ease: "easeOut"
    }
  }
}

const formVariants = {
  hidden: { opacity: 0, x: -20 },
  visible: {
    opacity: 1,
    x: 0,
    transition: {
      duration: 0.5,
      ease: "easeOut"
    }
  }
}

const buttonVariants = {
  hover: {
    scale: 1.05,
    transition: {
      duration: 0.2,
      ease: "easeInOut"
    }
  },
  tap: {
    scale: 0.95
  }
}

export default function TextPage() {
  const router = useRouter()
  const { addResult } = useResults()
  const [title, setTitle] = React.useState("")
  const [text, setText] = React.useState("")
  const [loading, setLoading] = React.useState(false)

  const onProcess = async () => {
    if (!text.trim()) return
    setLoading(true)
    try {
      const res = await fetch("/api/process-text", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ transcript: text, title }),
      })
      const json = await res.json()
      const result = json?.result ?? generateFromTranscript(text, { title })
      addResult(result)
      router.push(`/results/${result.id}`)
    } catch (e) {
      console.error("[v0] Text processing error:", e)
      const result = generateFromTranscript(text, { title })
      addResult(result)
      router.push(`/results/${result.id}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <motion.main 
      className="container mx-auto max-w-3xl px-4 py-10"
      variants={containerVariants}
      initial="hidden"
      animate="visible"
    >
      <motion.div variants={cardVariants}>
        <Card>
          <CardHeader>
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.2 }}
            >
              <CardTitle>Paste Transcript</CardTitle>
            </motion.div>
          </CardHeader>
          <CardContent className="space-y-4">
            <motion.div
              variants={formVariants}
              initial="hidden"
              animate="visible"
              transition={{ delay: 0.3 }}
            >
              <Input
                placeholder="Optional title (e.g., Sprint Planning, Q3 Roadmap)"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="transition-all duration-200 focus:scale-[1.02] focus:shadow-lg"
              />
            </motion.div>
            
            <motion.div
              variants={formVariants}
              initial="hidden"
              animate="visible"
              transition={{ delay: 0.4 }}
            >
              <Textarea
                placeholder="Paste full transcript here..."
                className="min-h-[240px] transition-all duration-200 focus:scale-[1.01] focus:shadow-lg"
                value={text}
                onChange={(e) => setText(e.target.value)}
              />
            </motion.div>
            
            <motion.div 
              className="flex items-center justify-end"
              variants={formVariants}
              initial="hidden"
              animate="visible"
              transition={{ delay: 0.5 }}
            >
              <motion.div variants={buttonVariants} whileHover="hover" whileTap="tap">
                <Button onClick={onProcess} disabled={!text.trim() || loading}>
                  {loading ? "Processing..." : "Process Transcript"}
                </Button>
              </motion.div>
            </motion.div>
          </CardContent>
        </Card>
      </motion.div>
    </motion.main>
  )
}
