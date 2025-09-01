// Key points list

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

export function KeyPoints({ points }: { points: string[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-balance">Key Points</CardTitle>
      </CardHeader>
      <CardContent>
        <ul className="list-disc pl-5 space-y-2">
          {points.map((p, i) => (
            <li key={i} className="leading-relaxed">
              {p}
            </li>
          ))}
        </ul>
      </CardContent>
    </Card>
  )
}
