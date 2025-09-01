// Participants chips

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"

export function Participants({ names }: { names: string[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Participants</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="flex flex-wrap gap-2">
          {names.map((n, i) => (
            <Badge key={i} variant="secondary">
              {n}
            </Badge>
          ))}
          {names.length === 0 && <p className="text-sm text-muted-foreground">No participants detected</p>}
        </div>
      </CardContent>
    </Card>
  )
}
