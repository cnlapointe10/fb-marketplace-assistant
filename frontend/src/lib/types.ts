export type ItemStatus =
  | 'pending'
  | 'processing'
  | 'analyzed'
  | 'listed'
  | 'exported'
  | 'archived'

export type ListingCondition = 'new' | 'like_new' | 'good' | 'fair' | 'poor'
export type ListingExportStatus = 'draft' | 'queued' | 'exported'
export type ExportBatchStatus = 'pending' | 'completed' | 'failed'
export type SearchSource = 'ebay_active' | 'ebay_sold' | 'retail' | 'manual'

export interface Photo {
  id: string
  item_id: string
  created_at: string
  file_path: string
  processed_path: string | null
  original_filename: string
  file_size: number
  metadata_json: Record<string, unknown> | null
}

export interface DealAnalysis {
  id: string
  item_id: string
  created_at: string
  updated_at: string
  estimated_market_value: string | null
  recommended_listing_price: string | null
  estimated_profit: string | null
  max_buy_price: string | null
  deal_score: number | null
  confidence_score: number | null
  reasoning: string | null
  comp_count: number
}

export interface GeneratedListing {
  id: string
  item_id: string
  created_at: string
  updated_at: string
  generated_title: string
  generated_description: string
  generated_price: string
  category: string
  condition: ListingCondition
  tags: string[]
  shipping_notes: string | null
  pickup_notes: string | null
  export_status: ListingExportStatus
  user_edited: boolean
  export_batch_id: string | null
}

export interface Item {
  id: string
  created_at: string
  updated_at: string
  status: ItemStatus
  raw_description: string | null
  extracted_title: string | null
  extracted_brand: string | null
  extracted_model: string | null
  extracted_condition: string | null
  estimated_category: string | null
  ai_confidence: number | null
}

export interface ItemDetail extends Item {
  photos: Photo[]
  analysis: DealAnalysis | null
  listing: GeneratedListing | null
}

export interface CompResult {
  id: string
  comp_search_id: string
  created_at: string
  title: string
  price: string
  shipping: string | null
  sold_status: boolean
  source_url: string | null
  source_name: string
}

export interface CompSearch {
  id: string
  item_id: string
  created_at: string
  search_query: string
  source: SearchSource
  status: string
  results: CompResult[]
}

export interface ExportBatch {
  id: string
  created_at: string
  updated_at: string
  export_path: string
  row_count: number
  template_used: string
  status: ExportBatchStatus
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

// Request types
export interface CreateItemRequest {
  raw_description?: string
}

export interface UpdateItemRequest {
  raw_description?: string
  status?: ItemStatus
  extracted_title?: string
  extracted_brand?: string
  extracted_model?: string
  extracted_condition?: string
  estimated_category?: string
}

export interface UpdateListingRequest {
  generated_title?: string
  generated_description?: string
  generated_price?: number
  category?: string
  condition?: ListingCondition
  tags?: string[]
  shipping_notes?: string
  pickup_notes?: string
}

export interface CreateExportRequest {
  listing_ids: string[]
}

export interface TaskResponse {
  task_id: string
  status: string
}

export interface ExportTaskResponse extends TaskResponse {
  batch_id: string
}
