// History Page

"use client"

import Link from "next/link"
import { useResults } from "@/hooks/use-results"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { motion, Variants } from "framer-motion"

// Animation variants
const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
      delayChildren: 0.2
    }
  }
}

const itemVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.5,
      ease: "easeOut" as const
    }
  }
}

const cardVariants = {
  hidden: { opacity: 0, scale: 0.95 },
  visible: {
    opacity: 1,
    scale: 1,
    transition: {
      duration: 0.4,
      ease: "easeOut" as const
    }
  },
  hover: {
    scale: 1.02,
    y: -5,
    transition: {
      duration: 0.2,
      ease: "easeInOut" as const
    }
  }
}

const buttonVariants = {
  hover: {
    scale: 1.05,
    transition: {
      duration: 0.2,
      ease: "easeInOut" as const
    }
  },
  tap: {
    scale: 0.95
  }
}

export default function HistoryPage() {
  const { results } = useResults()

  return (
    <motion.main 
      className="container mx-auto max-w-4xl px-4 py-10 space-y-6"
      variants={containerVariants}
      initial="hidden"
      animate="visible"
    >
      <motion.header 
        className="flex items-center justify-between"
        variants={itemVariants}
      >
        <motion.h1 
          className="text-2xl font-semibold"
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.6, delay: 0.3 }}
        >
          History
        </motion.h1>
        <motion.div variants={buttonVariants} whileHover="hover" whileTap="tap">
          <Button asChild variant="secondary">
            <Link href="/">Home</Link>
          </Button>
        </motion.div>
      </motion.header>

      {results.length === 0 ? (
        <motion.p 
          className="text-sm text-muted-foreground"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
        >
          No history yet. Process an audio or transcript to see it here.
        </motion.p>
      ) : (
        <motion.div 
          className="grid gap-4"
          variants={containerVariants}
        >
          {results.map((r, index) => (
            <motion.div
              key={r.id}
              variants={cardVariants}
              whileHover="hover"
              initial="hidden"
              animate="visible"
              transition={{ delay: 0.5 + index * 0.1 }}
            >
              <Card className="cursor-pointer">
                <CardHeader>
                  <CardTitle className="text-balance">{r.title}</CardTitle>
                </CardHeader>
                <CardContent className="flex flex-wrap items-center justify-between gap-4">
                  <motion.div 
                    className="text-sm text-muted-foreground"
                    initial={{ opacity: 0, x: -10 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: 0.6 + index * 0.1 }}
                  >
                    {r.sourceType === "audio" ? "Audio" : "Transcript"} • {new Date(r.createdAt).toLocaleString()}
                  </motion.div>
                  <motion.div variants={buttonVariants} whileHover="hover" whileTap="tap">
                    <Button asChild>
                      <Link href={`/results/${r.id}`}>Open</Link>
                    </Button>
                  </motion.div>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </motion.div>
      )}
    </motion.main>
  )
}
