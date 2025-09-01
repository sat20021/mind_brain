// Results Page (Analysis Dashboard)

"use client"

import { useParams, useRouter } from "next/navigation"
import { useResult } from "@/hooks/use-results"
import { SummaryCard } from "@/components/results/summary-card"
import { KeyPoints } from "@/components/results/key-points"
import { ActionItemsTable } from "@/components/results/action-items-table"
import { Participants } from "@/components/results/participants"
import { Metadata } from "@/components/results/metadata"
import { TasksByPriorityChart } from "@/components/results/tasks-by-priority-chart"
import { Button } from "@/components/ui/button"
import { Separator } from "@/components/ui/separator"
import { downloadJSON } from "@/utils/download"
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
      ease: "easeOut"
    }
  }
}

const headerVariants = {
  hidden: { opacity: 0, y: -20 },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.6,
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

export default function ResultsPage() {
  const params = useParams<{ id: string }>()
  const { result } = useResult(params.id)
  const router = useRouter()

  if (!result) {
    return (
      <motion.main 
        className="container mx-auto max-w-5xl px-4 py-10"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        <p className="text-sm text-muted-foreground mb-4">We couldn't find that result locally.</p>
        <motion.div variants={buttonVariants} whileHover="hover" whileTap="tap">
          <Button variant="secondary" onClick={() => router.push("/")}>
            Go Home
          </Button>
        </motion.div>
      </motion.main>
    )
  }

  const chartData = [
    { name: "High", value: result.priorityCounts.High },
    { name: "Medium", value: result.priorityCounts.Medium },
    { name: "Low", value: result.priorityCounts.Low },
  ]

  return (
    <motion.main 
      className="container mx-auto max-w-6xl px-4 py-8 space-y-6"
      variants={containerVariants}
      initial="hidden"
      animate="visible"
    >
      <motion.header 
        className="flex items-center justify-between"
        variants={headerVariants}
      >
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.6, delay: 0.3 }}
        >
          <h1 className="text-2xl font-semibold text-balance">{result.title}</h1>
          <p className="text-sm text-muted-foreground">Analysis dashboard</p>
        </motion.div>
        <motion.div 
          className="flex items-center gap-2"
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
        >
          <motion.div variants={buttonVariants} whileHover="hover" whileTap="tap">
            <Button variant="outline" onClick={() => downloadJSON(`${result.title || "meeting"}-analysis.json`, result)}>
              Download JSON
            </Button>
          </motion.div>
          <motion.div variants={buttonVariants} whileHover="hover" whileTap="tap">
            <Button variant="secondary" onClick={() => window.print()}>
              Print as PDF
            </Button>
          </motion.div>
        </motion.div>
      </motion.header>

      <motion.div
        initial={{ opacity: 0, scaleX: 0 }}
        animate={{ opacity: 1, scaleX: 1 }}
        transition={{ duration: 0.6, delay: 0.5 }}
      >
        <Separator />
      </motion.div>

      {result.audioUrl && (
        <motion.section 
          className="space-y-2"
          variants={itemVariants}
        >
          <h2 className="text-lg font-medium">Audio</h2>
          <motion.audio 
            src={result.audioUrl} 
            controls 
            className="w-full"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 }}
          />
        </motion.section>
      )}

      <motion.section 
        className="grid gap-6 md:grid-cols-3"
        variants={itemVariants}
      >
        <motion.div 
          className="md:col-span-2 space-y-6"
          variants={containerVariants}
        >
          <motion.div variants={itemVariants}>
            <SummaryCard summary={result.summary} />
          </motion.div>
          <motion.div variants={itemVariants}>
            <KeyPoints points={result.keyPoints} />
          </motion.div>
          <motion.div variants={itemVariants}>
            <ActionItemsTable items={result.actionItems} />
          </motion.div>
        </motion.div>
        <motion.div 
          className="space-y-6"
          variants={containerVariants}
        >
          <motion.div variants={itemVariants}>
            <Participants names={result.participants} />
          </motion.div>
          <motion.div variants={itemVariants}>
            <Metadata
              durationMinutes={result.durationMinutes}
              sourceType={result.sourceType}
              fileName={result.fileName}
              createdAt={result.createdAt}
            />
          </motion.div>
          <motion.div variants={itemVariants}>
            <TasksByPriorityChart data={chartData} />
          </motion.div>
        </motion.div>
      </motion.section>
    </motion.main>
  )
}
