"use client"

import { useMemo } from "react"
import ProductCard from "./product-card"
import { SAMPLE_PRODUCTS } from "@/lib/sample-products"

interface ProductGridProps {
  searchQuery: string
}

export default function ProductGrid({ searchQuery }: ProductGridProps) {
  const filteredProducts = useMemo(() => {
    if (!searchQuery.trim()) return SAMPLE_PRODUCTS

    const query = searchQuery.toLowerCase()
    return SAMPLE_PRODUCTS.filter(
      (product) =>
        product.name.toLowerCase().includes(query) ||
        product.color.toLowerCase().includes(query) ||
        product.category.toLowerCase().includes(query),
    )
  }, [searchQuery])

  return (
    <div>
      {filteredProducts.length === 0 ? (
        <div className="text-center py-12">
          <p className="text-slate-600 text-lg">No products found for "{searchQuery}"</p>
          <p className="text-slate-500 mt-2">Try searching for different keywords</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredProducts.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      )}
    </div>
  )
}
