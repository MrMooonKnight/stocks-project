"use client"

import Link from "next/link"
import { Portfolio } from "@/lib/api/portfolios"
import { ArrowRight } from "lucide-react"

interface PortfolioListProps {
  portfolios: Portfolio[]
}

export function PortfolioList({ portfolios }: PortfolioListProps) {
  return (
    <div className="bg-card rounded-lg border p-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-semibold">Your Portfolios</h2>
        <Link
          href="/portfolios/new"
          className="text-sm text-primary hover:underline flex items-center gap-1"
        >
          Create New <ArrowRight className="h-4 w-4" />
        </Link>
      </div>
      {portfolios.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {portfolios.map((portfolio) => (
            <Link
              key={portfolio.portfolio_id}
              href={`/portfolios/${portfolio.portfolio_id}`}
              className="p-4 border rounded-lg hover:border-primary transition-colors"
            >
              <h3 className="font-semibold text-lg">{portfolio.name}</h3>
              {portfolio.description && (
                <p className="text-sm text-muted-foreground mt-1">{portfolio.description}</p>
              )}
              {portfolio.strategy_type && (
                <span className="inline-block mt-2 text-xs px-2 py-1 bg-primary/10 text-primary rounded">
                  {portfolio.strategy_type}
                </span>
              )}
            </Link>
          ))}
        </div>
      ) : (
        <div className="text-center text-muted-foreground py-8">
          No portfolios yet. Create your first portfolio to get started.
        </div>
      )}
    </div>
  )
}



