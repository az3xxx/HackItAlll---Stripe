"use client"

import { useState } from "react"
import ProductGrid from "@/components/product-grid"
import SearchBar from "@/components/search-bar"

export default function Home() {
  const [searchQuery, setSearchQuery] = useState("")

  return (
    <main className="min-h-screen bg-background">
      {/* Header */}
      <div className="bg-gradient-to-b from-white to-slate-50 border-b border-slate-200 py-8">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-4xl font-bold text-slate-900 text-balance mb-2">Discover Products</h1>
          <p className="text-slate-600">Search for products by name, color, or category</p>
        </div>
      </div>

      {/* Search Section */}
      <div className="bg-white border-b border-slate-200 sticky top-0 z-40">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <SearchBar value={searchQuery} onChange={setSearchQuery} />
        </div>
      </div>

      {/* Products Grid */}
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <ProductGrid searchQuery={searchQuery} />
      </div>
    </main>
  )
}
