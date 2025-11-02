"use client"

import { TrendingUp, TrendingDown, DollarSign } from "lucide-react"

interface SummaryData {
  total_value?: number
  total_gain_loss?: number
  today_gain_loss?: number
  total_gain_loss_percent?: number
  today_gain_loss_percent?: number
}

interface DashboardSummaryProps {
  data?: SummaryData
}

export function DashboardSummary({ data }: DashboardSummaryProps) {
  const formatCurrency = (value?: number) => {
    if (value === undefined) return "₨ 0"
    return new Intl.NumberFormat("en-PK", {
      style: "currency",
      currency: "PKR",
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value)
  }

  const formatPercent = (value?: number) => {
    if (value === undefined) return "0.00%"
    const sign = value >= 0 ? "+" : ""
    return `${sign}${value.toFixed(2)}%`
  }

  const isPositive = (value?: number) => value !== undefined && value >= 0

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      <div className="bg-card rounded-lg border p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-muted-foreground">Total Portfolio Value</p>
            <p className="text-3xl font-bold mt-2">{formatCurrency(data?.total_value)}</p>
          </div>
          <DollarSign className="h-8 w-8 text-primary" />
        </div>
      </div>

      <div className="bg-card rounded-lg border p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-muted-foreground">Total Gain/Loss</p>
            <div className="flex items-center gap-2 mt-2">
              <p className={`text-3xl font-bold ${isPositive(data?.total_gain_loss) ? "text-secondary" : "text-destructive"}`}>
                {formatCurrency(data?.total_gain_loss)}
              </p>
              {isPositive(data?.total_gain_loss) ? (
                <TrendingUp className="h-5 w-5 text-secondary" />
              ) : (
                <TrendingDown className="h-5 w-5 text-destructive" />
              )}
            </div>
            <p className={`text-sm mt-1 ${isPositive(data?.total_gain_loss) ? "text-secondary" : "text-destructive"}`}>
              {formatPercent(data?.total_gain_loss_percent)}
            </p>
          </div>
        </div>
      </div>

      <div className="bg-card rounded-lg border p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-muted-foreground">Today's Gain/Loss</p>
            <div className="flex items-center gap-2 mt-2">
              <p className={`text-3xl font-bold ${isPositive(data?.today_gain_loss) ? "text-secondary" : "text-destructive"}`}>
                {formatCurrency(data?.today_gain_loss)}
              </p>
              {isPositive(data?.today_gain_loss) ? (
                <TrendingUp className="h-5 w-5 text-secondary" />
              ) : (
                <TrendingDown className="h-5 w-5 text-destructive" />
              )}
            </div>
            <p className={`text-sm mt-1 ${isPositive(data?.today_gain_loss) ? "text-secondary" : "text-destructive"}`}>
              {formatPercent(data?.today_gain_loss_percent)}
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}



