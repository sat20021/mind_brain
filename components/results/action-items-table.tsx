// Action items table

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"
import type { ActionItem } from "@/types/analysis"

function PriorityBadge({ p }: { p: "High" | "Medium" | "Low" }) {
  const color =
    p === "High"
      ? "bg-red-100 text-red-800"
      : p === "Medium"
        ? "bg-yellow-100 text-yellow-800"
        : "bg-green-100 text-green-800"
  return <Badge className={color}>{p}</Badge>
}

export function ActionItemsTable({ items }: { items: ActionItem[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-balance">Action Items</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="rounded-md border">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Task</TableHead>
                <TableHead>Assignee</TableHead>
                <TableHead>Priority</TableHead>
                <TableHead>Due</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {items.map((item) => (
                <TableRow key={item.id}>
                  <TableCell className="max-w-xl">{item.task}</TableCell>
                  <TableCell>{item.assignee || "-"}</TableCell>
                  <TableCell>
                    <PriorityBadge p={item.priority} />
                  </TableCell>
                  <TableCell>{item.dueDate || "-"}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </CardContent>
    </Card>
  )
}
