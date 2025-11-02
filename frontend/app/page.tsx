import { redirect } from "next/navigation"
import { Dashboard } from "@/components/dashboard/dashboard"

export default function Home() {
  // In a real app, check authentication here
  // For now, redirect to dashboard
  return <Dashboard />
}



