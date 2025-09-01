// Metadata block including duration and source

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

export function Metadata({
  durationMinutes,
  sourceType,
  fileName,
  createdAt,
}: {
  durationMinutes?: number
  sourceType: "audio" | "text"
  fileName?: string
  createdAt: string
}) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Details</CardTitle>
      </CardHeader>
      <CardContent className="space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-sm text-muted-foreground">Source</span>
          <span className="font-medium">{sourceType === "audio" ? "Audio" : "Transcript"}</span>
        </div>
        {fileName && (
          <div className="flex items-center justify-between">
            <span className="text-sm text-muted-foreground">File</span>
            <span className="font-medium">{fileName}</span>
          </div>
        )}
        {typeof durationMinutes === "number" && (
          <div className="flex items-center justify-between">
            <span className="text-sm text-muted-foreground">Duration</span>
            <span className="font-medium">{durationMinutes} min</span>
          </div>
        )}
        <div className="flex items-center justify-between">
          <span className="text-sm text-muted-foreground">Processed</span>
          <span className="font-medium">{new Date(createdAt).toLocaleString()}</span>
        </div>
      </CardContent>
    </Card>
  )
}
