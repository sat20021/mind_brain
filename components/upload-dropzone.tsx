// Accessible drag & drop uploader for audio files

"use client"

import React from "react"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"
import { motion, AnimatePresence, Variants } from "framer-motion"

const ACCEPTED = ["audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav", "audio/ogg", "audio/m4a", "audio/flac"]

export interface UploadDropzoneProps {
  onFileSelected: (file: File) => void
  uploading?: boolean
  className?: string
}

export function UploadDropzone({ onFileSelected, uploading, className }: UploadDropzoneProps) {
  const inputRef = React.useRef<HTMLInputElement>(null)
  const [isOver, setIsOver] = React.useState(false)

  const onDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    setIsOver(false)
    const f = e.dataTransfer.files?.[0]
    if (f) onFileSelected(f)
  }

  const onBrowse = () => inputRef.current?.click()

  const onChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0]
    if (f) onFileSelected(f)
  }

  return (
    <motion.div
      onDragOver={(e) => {
        e.preventDefault()
        setIsOver(true)
      }}
      onDragLeave={() => setIsOver(false)}
      onDrop={onDrop}
      className={cn(
        "rounded-lg border border-dashed p-8 text-center transition-colors",
        isOver ? "border-primary bg-primary/5" : "border-muted-foreground/30",
        className,
      )}
      aria-label="Audio file upload area"
      initial={{ opacity: 0, y: 20 }}
      animate={isOver ? {
        opacity: 1,
        y: 0,
        scale: 1.05,
        borderColor: "hsl(var(--primary))",
        backgroundColor: "hsl(var(--primary) / 0.1)"
      } : {
        opacity: 1,
        y: 0,
        scale: 1,
        borderColor: "hsl(var(--muted-foreground) / 0.3)",
        backgroundColor: "transparent"
      }}
      whileHover={{ 
        scale: isOver ? 1.07 : 1.02,
        transition: { duration: 0.2 }
      }}
      transition={{ duration: 0.2 }}
    >
      <input ref={inputRef} type="file" accept={ACCEPTED.join(",")} onChange={onChange} className="sr-only" />
      
      <AnimatePresence mode="wait">
        {isOver ? (
          <motion.div
            key="drag-over"
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.8 }}
            transition={{ duration: 0.2 }}
            className="mb-4"
          >
            <motion.div
              animate={{ 
                y: [0, -5, 0],
                scale: [1, 1.1, 1]
              }}
              transition={{ 
                duration: 1.5,
                repeat: Infinity,
                ease: "easeInOut"
              }}
              className="text-4xl mb-2"
            >
              📁
            </motion.div>
            <p className="text-sm text-primary font-medium">
              Drop your audio file here!
            </p>
          </motion.div>
        ) : (
          <motion.div
            key="default"
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.8 }}
            transition={{ duration: 0.2 }}
            className="mb-4"
          >
            <motion.div
              animate={{ 
                y: [0, -2, 0],
                rotate: [0, 2, -2, 0]
              }}
              transition={{ 
                duration: 3,
                repeat: Infinity,
                ease: "easeInOut"
              }}
              className="text-4xl mb-2"
            >
              🎵
            </motion.div>
            <p className="text-sm text-muted-foreground">
              Drag & drop your audio file here (MP3, WAV, M4A, OGG, FLAC) or browse
            </p>
          </motion.div>
        )}
      </AnimatePresence>

      <motion.div
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
      >
        <Button onClick={onBrowse} disabled={!!uploading} aria-disabled={!!uploading}>
          {uploading ? "Uploading..." : "Browse Files"}
        </Button>
      </motion.div>
    </motion.div>
  )
}
