"use client"

import { useQuery } from "@tanstack/react-query"
import { portfolioApi } from "@/lib/api/portfolios"
import { DashboardSummary } from "./dashboard-summary"
import { AssetAllocation } from "./asset-allocation"
import { MarketIndices } from "./market-indices"
import { PortfolioList } from "./portfolio-list"

export function Dashboard() {
  const { data: summary, isLoading: summaryLoading } = useQuery({
    queryKey: ["user-summary"],
    queryFn: portfolioApi.getUserSummary,
  })

  const { data: allocation, isLoading: allocationLoading } = useQuery({
    queryKey: ["asset-allocation"],
    queryFn: portfolioApi.getAssetAllocation,
  })

  const { data: portfolios, isLoading: portfoliosLoading } = useQuery({
    queryKey: ["portfolios"],
    queryFn: portfolioApi.getPortfolios,
  })

  if (summaryLoading || allocationLoading || portfoliosLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-lg">Loading dashboard...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      <div className="container mx-auto py-8 space-y-6">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-foreground">Investment Dashboard</h1>
          <p className="text-muted-foreground mt-2">
            Your complete investment overview
          </p>
        </div>

        <DashboardSummary data={summary} />

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <AssetAllocation data={allocation} />
          <MarketIndices />
        </div>

        <PortfolioList portfolios={portfolios || []} />
      </div>
    </div>
  )
}



