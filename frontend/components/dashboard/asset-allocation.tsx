"use client"

import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from "recharts"

interface AllocationData {
  stocks?: number
  mutual_funds?: number
  gold?: number
  cash?: number
}

interface AssetAllocationProps {
  data?: AllocationData
}

const COLORS = {
  stocks: "#1e3a8a", // Navy blue
  mutual_funds: "#10b981", // Emerald green
  gold: "#fbbf24", // Gold
  cash: "#6b7280", // Gray
}

export function AssetAllocation({ data }: AssetAllocationProps) {
  const chartData = data
    ? [
        { name: "Stocks", value: data.stocks || 0 },
        { name: "Mutual Funds", value: data.mutual_funds || 0 },
        { name: "Gold", value: data.gold || 0 },
        { name: "Cash", value: data.cash || 0 },
      ].filter((item) => item.value > 0)
    : []

  return (
    <div className="bg-card rounded-lg border p-6">
      <h2 className="text-xl font-semibold mb-4">Asset Allocation</h2>
      {chartData.length > 0 ? (
        <ResponsiveContainer width="100%" height={300}>
          <PieChart>
            <Pie
              data={chartData}
              cx="50%"
              cy="50%"
              labelLine={false}
              label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
              outerRadius={80}
              fill="#8884d8"
              dataKey="value"
            >
              {chartData.map((entry, index) => {
                const colorKey = entry.name.toLowerCase().replace(" ", "_") as keyof typeof COLORS
                return <Cell key={`cell-${index}`} fill={COLORS[colorKey] || "#8884d8"} />
              })}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      ) : (
        <div className="flex items-center justify-center h-[300px] text-muted-foreground">
          No allocation data available
        </div>
      )}
    </div>
  )
}



