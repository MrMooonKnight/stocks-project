"use client"

import { useEffect, useState } from "react"
import { getWebSocketClient } from "@/lib/websocket/client"
import { TrendingUp, TrendingDown } from "lucide-react"

interface IndexData {
  name: string
  value: number
  change: number
  changePercent: number
}

export function MarketIndices() {
  const [indices, setIndices] = useState<IndexData[]>([])
  const [wsClient] = useState(() => getWebSocketClient())

  useEffect(() => {
    wsClient.connect().then(() => {
      // Subscribe to PSX index updates
      wsClient.subscribe("ticker:PSX:KSE-100", (data) => {
        setIndices((prev) => {
          const updated = [...prev]
          const index = updated.find((i) => i.name === "KSE-100")
          if (index) {
            index.value = data.value || index.value
            index.change = data.change || index.change
            index.changePercent = data.changePercent || index.changePercent
          } else {
            updated.push({
              name: "KSE-100",
              value: data.value || 0,
              change: data.change || 0,
              changePercent: data.changePercent || 0,
            })
          }
          return updated
        })
      })

      wsClient.subscribe("ticker:PSX:KSE-30", (data) => {
        setIndices((prev) => {
          const updated = [...prev]
          const index = updated.find((i) => i.name === "KSE-30")
          if (index) {
            index.value = data.value || index.value
            index.change = data.change || index.change
            index.changePercent = data.changePercent || index.changePercent
          } else {
            updated.push({
              name: "KSE-30",
              value: data.value || 0,
              change: data.change || 0,
              changePercent: data.changePercent || 0,
            })
          }
          return updated
        })
      })
    })

    return () => {
      wsClient.disconnect()
    }
  }, [wsClient])

  const formatNumber = (value: number) => {
    return new Intl.NumberFormat("en-PK").format(value.toFixed(2))
  }

  const formatPercent = (value: number) => {
    const sign = value >= 0 ? "+" : ""
    return `${sign}${value.toFixed(2)}%`
  }

  return (
    <div className="bg-card rounded-lg border p-6">
      <h2 className="text-xl font-semibold mb-4">Market Indices</h2>
      <div className="space-y-4">
        {indices.length > 0 ? (
          indices.map((index) => (
            <div key={index.name} className="flex items-center justify-between p-4 bg-muted rounded-lg">
              <div>
                <p className="font-semibold">{index.name}</p>
                <p className="text-2xl font-bold mt-1">{formatNumber(index.value)}</p>
              </div>
              <div className={`flex items-center gap-2 ${index.change >= 0 ? "text-secondary" : "text-destructive"}`}>
                {index.change >= 0 ? (
                  <TrendingUp className="h-5 w-5" />
                ) : (
                  <TrendingDown className="h-5 w-5" />
                )}
                <div className="text-right">
                  <p className="font-semibold">{formatNumber(index.change)}</p>
                  <p className="text-sm">{formatPercent(index.changePercent)}</p>
                </div>
              </div>
            </div>
          ))
        ) : (
          <div className="text-center text-muted-foreground py-8">
            Connecting to market data...
          </div>
        )}
      </div>
    </div>
  )
}



