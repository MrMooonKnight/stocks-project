import apiClient from "./client"

export interface Portfolio {
  portfolio_id: string
  user_id: string
  name: string
  description?: string
  strategy_type?: string
  created_at: string
}

export interface Holding {
  holding_id: string
  portfolio_id: string
  asset_id: string
  quantity: number
  avg_cost_per_unit: number
  current_price?: number
  current_value?: number
  gain_loss?: number
  gain_loss_percent?: number
}

export interface Transaction {
  transaction_id: string
  portfolio_id: string
  asset_id: string
  transaction_type: "buy" | "sell"
  quantity: number
  price_per_unit: number
  transaction_date: string
  brokerage_fee?: number
  notes?: string
}

export const portfolioApi = {
  // Get all user portfolios
  getPortfolios: async (): Promise<Portfolio[]> => {
    const response = await apiClient.get("/portfolios")
    return response.data
  },

  // Get single portfolio
  getPortfolio: async (portfolioId: string): Promise<Portfolio> => {
    const response = await apiClient.get(`/portfolios/${portfolioId}`)
    return response.data
  },

  // Create portfolio
  createPortfolio: async (data: Partial<Portfolio>): Promise<Portfolio> => {
    const response = await apiClient.post("/portfolios", data)
    return response.data
  },

  // Get portfolio holdings
  getHoldings: async (portfolioId: string): Promise<Holding[]> => {
    const response = await apiClient.get(`/portfolios/${portfolioId}/holdings`)
    return response.data
  },

  // Get portfolio transactions
  getTransactions: async (portfolioId: string): Promise<Transaction[]> => {
    const response = await apiClient.get(`/portfolios/${portfolioId}/transactions`)
    return response.data
  },

  // Add transaction
  addTransaction: async (data: Partial<Transaction>): Promise<Transaction> => {
    const response = await apiClient.post("/transactions", data)
    return response.data
  },

  // Get user summary
  getUserSummary: async () => {
    const response = await apiClient.get("/user/summary")
    return response.data
  },

  // Get asset allocation
  getAssetAllocation: async () => {
    const response = await apiClient.get("/user/asset-allocation")
    return response.data
  },
}



