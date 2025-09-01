// Home / Dashboard

import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { HomeIcon, UploadIcon, FileText, BarChart3, HistoryIcon, Sparkles, Clock, Shield } from "lucide-react"
import { ThemeToggle } from "@/components/theme-toggle"
import { motion, Variants } from "framer-motion"

// Animation variants
const containerVariants: Variants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
      delayChildren: 0.2
    }
  }
}

const itemVariants: Variants = {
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

const cardVariants: Variants = {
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

const buttonVariants: Variants = {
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

export default function Page() {
  return (
    <motion.main 
      className="relative container mx-auto max-w-6xl px-4 py-8 md:py-10"
      initial="hidden"
      animate="visible"
      variants={containerVariants}
    >
      {/* gradient background: purple -> blue (within allowed scheme) */}
      <motion.div 
        aria-hidden="true" 
        className="pointer-events-none absolute inset-0 -z-10"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 1, delay: 0.5 }}
      >
        <div className="h-72 md:h-80 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-[#6D28D9]/25 via-transparent to-transparent" />
        <div className="h-72 md:h-80 bg-[radial-gradient(ellipse_at_bottom,_var(--tw-gradient-stops))] from-[#3B82F6]/20 via-transparent to-transparent" />
      </motion.div>

      <motion.header 
        className="mb-8 md:mb-12 flex items-center justify-between"
        variants={itemVariants}
      >
        <motion.div
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          <Link
            href="/"
            className="inline-flex items-center gap-2 rounded-md border border-white/10 bg-white/5 px-3 py-2 text-sm font-medium backdrop-blur"
          >
            <div className="size-5 rounded-full bg-gradient-to-br from-[#6366F1] to-[#8B5CF6]" aria-hidden />
            <span>Meeting Brain</span>
          </Link>
        </motion.div>

        <nav aria-label="Primary" className="hidden md:block">
          <ul className="flex items-center gap-1 rounded-full border border-white/10 bg-white/5 p-1 backdrop-blur">
            <li>
              <Link
                href="/"
                aria-current="page"
                className="inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-sm bg-white/10"
              >
                <HomeIcon className="size-4" aria-hidden />
                Home
              </Link>
            </li>
            <li>
              <Link
                href="/upload"
                className="inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-sm hover:bg-white/10"
              >
                <UploadIcon className="size-4" aria-hidden />
                Upload
              </Link>
            </li>
            <li>
              <Link
                href="/text"
                className="inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-sm hover:bg-white/10"
              >
                <FileText className="size-4" aria-hidden />
                Text Input
              </Link>
            </li>
            <li>
              <Link
                href="/results"
                className="inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-sm hover:bg-white/10"
              >
                <BarChart3 className="size-4" aria-hidden />
                Results
              </Link>
            </li>
            <li>
              <Link
                href="/history"
                className="inline-flex items-center gap-2 rounded-full px-3 py-1.1 text-sm hover:bg-white/10"
              >
                <HistoryIcon className="size-4" aria-hidden />
                History
              </Link>
            </li>
          </ul>
        </nav>
        
        <ThemeToggle />
              </motion.header>

      <motion.section 
        className="text-center"
        variants={itemVariants}
      >
        {/* badge */}
        <motion.div 
          className="mx-auto mb-4 inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3 py-1.5 text-xs font-medium backdrop-blur"
          whileHover={{ scale: 1.05 }}
          transition={{ duration: 0.2 }}
        >
          <div className="size-3 rounded-full bg-gradient-to-br from-[#6366F1] to-[#8B5CF6]" aria-hidden />
          Meeting Brain
        </motion.div>

        <motion.h1 
          className="text-4xl md:text-5xl font-semibold text-balance"
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.3 }}
        >
          AI-Powered Meeting Intelligence
        </motion.h1>
        <motion.p 
          className="mx-auto mt-3 max-w-2xl text-muted-foreground text-pretty"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.5 }}
        >
          Transform your meeting recordings and transcripts into actionable insights. Get summaries, action items, and
          key decisions in minutes.
        </motion.p>

        <motion.div 
          className="mt-6 flex items-center justify-center gap-3"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.7 }}
        >
          <motion.div variants={buttonVariants} whileHover="hover" whileTap="tap">
            <Button asChild className="bg-gradient-to-r from-[#6366F1] to-[#8B5CF6] text-white shadow hover:opacity-90">
              <Link href="/upload">
                <UploadIcon className="mr-2 size-4" />
                Upload Recording
              </Link>
            </Button>
          </motion.div>
          <motion.div variants={buttonVariants} whileHover="hover" whileTap="tap">
            <Button asChild variant="secondary">
              <Link href="/text">
                <FileText className="mr-2 size-4" />
                Paste Transcript
              </Link>
            </Button>
          </motion.div>
        </motion.div>

        <motion.div 
          className="mt-4"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.8, delay: 0.9 }}
        >
          <Link href="/history" className="text-sm text-[#8B5CF6] hover:underline">
            View Sample Results →
          </Link>
        </motion.div>
      </motion.section>

      <motion.section 
        className="mt-10 grid gap-4 sm:grid-cols-2 md:grid-cols-4"
        variants={itemVariants}
      >
        {[
          { value: "95%", label: "Transcription Accuracy" },
          { value: "2 min", label: "Average Processing Time" },
          { value: "50+", label: "Supported Languages" },
          { value: "99.9%", label: "Uptime Guaranteed" }
        ].map((stat, index) => (
          <motion.div
            key={index}
            variants={cardVariants}
            whileHover="hover"
            initial="hidden"
            animate="visible"
            transition={{ delay: index * 0.1 }}
          >
            <Card className="border-white/10 bg-white/5 backdrop-blur cursor-pointer">
              <CardContent className="p-5 text-center">
                <motion.div 
                  className="text-2xl font-semibold text-[#8B5CF6]"
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  transition={{ duration: 0.5, delay: 0.8 + index * 0.1, type: "spring", stiffness: 200 }}
                >
                  {stat.value}
                </motion.div>
                <div className="mt-1 text-sm text-muted-foreground">{stat.label}</div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </motion.section>

      <motion.section 
        className="mt-14 md:mt-16"
        variants={itemVariants}
      >
        <motion.h2 
          className="text-center text-2xl md:text-3xl font-semibold"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.2 }}
        >
          Why Choose Meeting Brain?
        </motion.h2>
        <motion.p 
          className="mx-auto mt-2 max-w-2xl text-center text-sm text-muted-foreground"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.4 }}
        >
          Powered by cutting-edge AI to give you the most accurate and insightful meeting analysis available.
        </motion.p>

        <div className="mt-8 grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[
            {
              icon: Sparkles,
              title: "AI-Powered Analysis",
              description: "Advanced machine learning extracts key insights from your meetings automatically."
            },
            {
              icon: Clock,
              title: "Save Time",
              description: "Get comprehensive summaries in minutes instead of hours of manual note taking."
            },
            {
              icon: BarChart3,
              title: "Visual Insights",
              description: "Interactive dashboards show action items, participants, and key decisions."
            },
            {
              icon: Shield,
              title: "Secure & Private",
              description: "Your meeting data is encrypted and processed with enterprise‑grade security."
            }
          ].map((feature, index) => (
            <motion.div
              key={index}
              variants={cardVariants}
              whileHover="hover"
              initial="hidden"
              animate="visible"
              transition={{ delay: 1.5 + index * 0.1 }}
            >
              <Card className="border-white/10 bg-white/5 backdrop-blur cursor-pointer">
                <CardContent className="p-6">
                  <div className="flex items-center gap-3">
                    <motion.div 
                      className="rounded-md bg-white/10 p-2"
                      whileHover={{ rotate: 360 }}
                      transition={{ duration: 0.6 }}
                    >
                      <feature.icon className="size-5 text-[#8B5CF6]" aria-hidden />
                    </motion.div>
                    <h3 className="font-medium">{feature.title}</h3>
                  </div>
                  <p className="mt-3 text-sm text-muted-foreground">
                    {feature.description}
                  </p>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </motion.section>

      <motion.section 
        className="mt-14 md:mt-16"
        variants={itemVariants}
      >
        <motion.h2 
          className="text-center text-2xl md:text-3xl font-semibold"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 2.0 }}
        >
          How It Works
        </motion.h2>
        <motion.p 
          className="mx-auto mt-2 max-w-2xl text-center text-sm text-muted-foreground"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 2.2 }}
        >
          Get insights from your meetings in three simple steps
        </motion.p>

        <div className="mt-8 grid gap-6 md:grid-cols-3">
          {[
            { number: "1", title: "Upload", description: "Upload your audio file or paste meeting transcript" },
            { number: "2", title: "Process", description: "Our AI analyzes content and extracts key insights" },
            { number: "3", title: "Analyze", description: "Get summaries, action items, and visual insights" }
          ].map((step, index) => (
            <motion.div 
              key={index}
              className="text-center"
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 2.4 + index * 0.2 }}
            >
              <motion.div 
                className="mx-auto mb-3 flex size-10 items-center justify-center rounded-full bg-white/10 text-sm font-medium"
                whileHover={{ scale: 1.1, rotate: 5 }}
                transition={{ duration: 0.3 }}
              >
                {step.number}
              </motion.div>
              <h3 className="font-medium">{step.title}</h3>
              <p className="mt-2 text-sm text-muted-foreground">{step.description}</p>
            </motion.div>
          ))}
        </div>
      </motion.section>

      <motion.section 
        className="mt-12 grid gap-6 md:grid-cols-2"
        variants={itemVariants}
      >
        {[
          {
            title: "Upload Audio",
            description: "Drag and drop an audio file and we'll process it for a concise summary and action items.",
            buttonText: "Get Started",
            href: "/upload",
            variant: "default" as const
          },
          {
            title: "Paste Transcript",
            description: "Already have a transcript? Paste it in and generate insights immediately.",
            buttonText: "Process Text",
            href: "/text",
            variant: "outline" as const
          }
        ].map((card, index) => (
          <motion.div
            key={index}
            variants={cardVariants}
            whileHover="hover"
            initial="hidden"
            animate="visible"
            transition={{ delay: 2.8 + index * 0.1 }}
          >
            <Card className="border-white/10 bg-white/5 backdrop-blur cursor-pointer">
              <CardContent className="p-6">
                <h3 className="font-medium mb-2">{card.title}</h3>
                <p className="text-sm text-muted-foreground mb-4">{card.description}</p>
                <motion.div variants={buttonVariants} whileHover="hover" whileTap="tap">
                  <Button asChild variant={card.variant}>
                    <Link href={card.href}>{card.buttonText}</Link>
                  </Button>
                </motion.div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </motion.section>

      <motion.section 
        className="mt-12 text-center"
        variants={itemVariants}
      >
        <motion.div variants={buttonVariants} whileHover="hover" whileTap="tap">
          <Button asChild variant="ghost">
            <Link href="/history">View History</Link>
          </Button>
        </motion.div>
      </motion.section>
    </motion.main>
  )
}
