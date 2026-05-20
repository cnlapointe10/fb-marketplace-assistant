import axios, { type AxiosInstance } from 'axios'
import type {
  CreateExportRequest,
  CreateItemRequest,
  ExportBatch,
  ExportTaskResponse,
  Item,
  ItemDetail,
  GeneratedListing,
  DealAnalysis,
  PaginatedResponse,
  Photo,
  TaskResponse,
  UpdateItemRequest,
  UpdateListingRequest,
} from './types'

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || ''

export const apiClient: AxiosInstance = axios.create({
  baseURL: `${BASE_URL}/api/v1`,
  headers: { 'Content-Type': 'application/json' },
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const message =
      error.response?.data?.detail || error.response?.data?.message || error.message
    return Promise.reject(new Error(Array.isArray(message) ? message[0]?.msg : message))
  }
)

export const itemsApi = {
  create: (data: CreateItemRequest) =>
    apiClient.post<Item>('/items', data).then((r) => r.data),

  list: (params?: {
    status?: string
    page?: number
    page_size?: number
  }): Promise<PaginatedResponse<Item>> =>
    apiClient.get<PaginatedResponse<Item>>('/items', { params }).then((r) => r.data),

  get: (id: string): Promise<ItemDetail> =>
    apiClient.get<ItemDetail>(`/items/${id}`).then((r) => r.data),

  update: (id: string, data: UpdateItemRequest): Promise<Item> =>
    apiClient.patch<Item>(`/items/${id}`, data).then((r) => r.data),

  delete: (id: string): Promise<void> =>
    apiClient.delete(`/items/${id}`).then(() => undefined),

  uploadPhotos: (id: string, files: File[]): Promise<Photo[]> => {
    const form = new FormData()
    files.forEach((f) => form.append('files', f))
    return apiClient
      .post<Photo[]>(`/items/${id}/photos`, form, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      .then((r) => r.data)
  },

  listPhotos: (id: string): Promise<Photo[]> =>
    apiClient.get<Photo[]>(`/items/${id}/photos`).then((r) => r.data),

  deletePhoto: (photoId: string): Promise<void> =>
    apiClient.delete(`/photos/${photoId}`).then(() => undefined),

  triggerAnalysis: (id: string): Promise<TaskResponse> =>
    apiClient.post<TaskResponse>(`/items/${id}/analyze`).then((r) => r.data),

  getAnalysis: (id: string): Promise<DealAnalysis> =>
    apiClient.get<DealAnalysis>(`/items/${id}/analysis`).then((r) => r.data),

  getListing: (id: string): Promise<GeneratedListing> =>
    apiClient.get<GeneratedListing>(`/items/${id}/listing`).then((r) => r.data),

  updateListing: (id: string, data: UpdateListingRequest): Promise<GeneratedListing> =>
    apiClient.put<GeneratedListing>(`/items/${id}/listing`, data).then((r) => r.data),

  regenerateListing: (id: string, force = false): Promise<TaskResponse> =>
    apiClient
      .post<TaskResponse>(`/items/${id}/listing/regenerate`, null, {
        params: { force },
      })
      .then((r) => r.data),
}

export const exportsApi = {
  create: (data: CreateExportRequest): Promise<ExportTaskResponse> =>
    apiClient.post<ExportTaskResponse>('/exports', data).then((r) => r.data),

  list: (params?: {
    page?: number
    page_size?: number
  }): Promise<PaginatedResponse<ExportBatch>> =>
    apiClient
      .get<PaginatedResponse<ExportBatch>>('/exports', { params })
      .then((r) => r.data),

  get: (id: string): Promise<ExportBatch> =>
    apiClient.get<ExportBatch>(`/exports/${id}`).then((r) => r.data),

  downloadUrl: (id: string): string =>
    `${BASE_URL}/api/v1/exports/${id}/download`,
}

export const queueApi = {
  status: (): Promise<{ active_tasks: number; queued_tasks: number; workers: string[] }> =>
    apiClient.get('/queue').then((r) => r.data),
}

export function photoUrl(filePath: string): string {
  return `${BASE_URL}/api/v1/files/${filePath}`
}
