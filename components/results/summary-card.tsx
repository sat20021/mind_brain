// Summary card

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

export function SummaryCard({ summary }: { summary: string }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-balance">Summary</CardTitle>
      </CardHeader>
      <CardContent>
        <p className="leading-relaxed text-pretty">{summary}</p>
      </CardContent>
    </Card>
  )
}
