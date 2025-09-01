// Upload Page with drag & drop, progress, audio preview

"use client"

import React from "react"
import { useRouter } from "next/navigation"
import { UploadDropzone } from "@/components/upload-dropzone"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { useResults } from "@/hooks/use-results"
import { generateFromAudioMeta } from "@/lib/mock-ai"
import { motion, AnimatePresence, Variants } from "framer-motion"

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

const progressVariants = {
  hidden: { opacity: 0, scaleX: 0 },
  visible: {
    opacity: 1,
    scaleX: 1,
    transition: {
      duration: 0.5,
      ease: "easeOut"
    }
  }
}

export default function UploadPage() {
  const router = useRouter()
  const { addResult } = useResults()
  const [file, setFile] = React.useState<File | null>(null)
  const [uploading, setUploading] = React.useState(false)
  const [progress, setProgress] = React.useState(0)
  const [audioUrl, setAudioUrl] = React.useState<string | undefined>()

  React.useEffect(() => {
    return () => {
      if (audioUrl) URL.revokeObjectURL(audioUrl)
    }
  }, [audioUrl])

  const onSelect = (f: File) => {
    setFile(f)
    setAudioUrl(URL.createObjectURL(f))
  }

  const onUpload = async () => {
    if (!file) return
    setUploading(true)
    setProgress(5)

    // Simulated upload progress
    const timer = setInterval(() => setProgress((p) => Math.min(95, p + 7)), 120)

    try {
      const fd = new FormData()
      fd.append("file", file)

      const res = await fetch("/api/process-audio", { method: "POST", body: fd })
      const json = await res.json()

      const result = json?.result ?? generateFromAudioMeta(file.name, file.size, audioUrl)
      result.audioUrl = result.audioUrl || audioUrl

      addResult(result)
      setProgress(100)
      clearInterval(timer)
      setUploading(false)
      router.push(`/results/${result.id}`)
    } catch (e) {
      clearInterval(timer)
      setUploading(false)
      console.error("[v0] Upload error:", e)
      const result = generateFromAudioMeta(file.name, file.size, audioUrl)
      addResult(result)
      router.push(`/results/${result.id}`)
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
              <CardTitle>Upload Audio</CardTitle>
            </motion.div>
          </CardHeader>
          <CardContent className="space-y-6">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.3 }}
            >
              <UploadDropzone onFileSelected={onSelect} uploading={uploading} />
            </motion.div>
            
            <AnimatePresence>
              {audioUrl && (
                <motion.div 
                  className="space-y-3"
                  initial={{ opacity: 0, height: 0, scale: 0.9 }}
                  animate={{ opacity: 1, height: "auto", scale: 1 }}
                  exit={{ opacity: 0, height: 0, scale: 0.9 }}
                  transition={{ duration: 0.4, ease: "easeInOut" }}
                >
                  <motion.audio 
                    src={audioUrl} 
                    controls 
                    className="w-full"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.2 }}
                  />
                  <motion.div 
                    className="text-sm text-muted-foreground"
                    initial={{ opacity: 0, x: -10 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: 0.3 }}
                  >
                    Selected: <span className="font-medium">{file?.name}</span>
                  </motion.div>
                </motion.div>
              )}
            </AnimatePresence>

            <AnimatePresence>
              {uploading && (
                <motion.div 
                  className="space-y-2"
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                  transition={{ duration: 0.3 }}
                >
                  <motion.div variants={progressVariants} initial="hidden" animate="visible">
                    <Progress value={progress} />
                  </motion.div>
                  <motion.p 
                    className="text-xs text-muted-foreground"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.2 }}
                  >
                    Uploading & processing...
                  </motion.p>
                </motion.div>
              )}
            </AnimatePresence>

            <motion.div 
              className="flex items-center justify-end gap-3"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.4 }}
            >
              <motion.div variants={buttonVariants} whileHover="hover" whileTap="tap">
                <Button
                  variant="ghost"
                  onClick={() => {
                    setFile(null)
                    setAudioUrl(undefined)
                  }}
                  disabled={uploading}
                >
                  Clear
                </Button>
              </motion.div>
              <motion.div variants={buttonVariants} whileHover="hover" whileTap="tap">
                <Button onClick={onUpload} disabled={!file || uploading}>
                  {uploading ? "Processing..." : "Upload & Process"}
                </Button>
              </motion.div>
            </motion.div>
          </CardContent>
        </Card>
      </motion.div>
    </motion.main>
  )
}
