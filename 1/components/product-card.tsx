"use client"

import { useState } from "react"
import { Heart, ShoppingCart } from "lucide-react"

interface Product {
  id: string
  name: string
  price: number
  color: string
  sizes: string[]
  image: string
  category: string
}

interface ProductCardProps {
  product: Product
}

export default function ProductCard({ product }: ProductCardProps) {
  const [isFavorite, setIsFavorite] = useState(false)
  const [selectedSize, setSelectedSize] = useState(product.sizes[0])

  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden hover:shadow-xl transition-shadow">
      {/* Image Container */}
      <div className="relative h-80 bg-slate-100 group overflow-hidden">
        <img
          src={product.image || "/placeholder.svg"}
          alt={product.name}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
        />
        <button
          onClick={() => setIsFavorite(!isFavorite)}
          className="absolute top-4 right-4 bg-white rounded-full p-2 shadow-md hover:shadow-lg transition-shadow"
        >
          <Heart
            className={`w-5 h-5 ${isFavorite ? "fill-red-500 text-red-500" : "text-slate-400 hover:text-red-500"}`}
          />
        </button>
      </div>

      {/* Product Info */}
      <div className="p-5">
        <div className="mb-3">
          <p className="text-xs text-slate-500 uppercase tracking-wide mb-1">{product.category}</p>
          <h3 className="text-lg font-semibold text-slate-900 text-balance">{product.name}</h3>
        </div>

        {/* Color and Price */}
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <span className="text-xs text-slate-600">Color:</span>
            <span className="px-2 py-1 bg-slate-100 text-slate-700 rounded text-sm font-medium">{product.color}</span>
          </div>
          <div className="text-right">
            <p className="text-2xl font-bold text-slate-900">${product.price}</p>
          </div>
        </div>

        {/* Size Selector */}
        <div className="mb-4">
          <label className="text-xs text-slate-600 uppercase tracking-wide mb-2 block">Size</label>
          <div className="flex gap-2">
            {product.sizes.map((size) => (
              <button
                key={size}
                onClick={() => setSelectedSize(size)}
                className={`px-3 py-2 rounded border text-sm font-medium transition-colors ${
                  selectedSize === size
                    ? "bg-blue-600 text-white border-blue-600"
                    : "border-slate-300 text-slate-700 hover:border-slate-400"
                }`}
              >
                {size}
              </button>
            ))}
          </div>
        </div>

        {/* Add to Cart Button */}
        <button className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 rounded-lg flex items-center justify-center gap-2 transition-colors">
          <ShoppingCart className="w-5 h-5" />
          Add to Cart
        </button>
      </div>
    </div>
  )
}
