import axios, {
    AxiosError,
    type AxiosInstance,
    type AxiosResponse,
    type InternalAxiosRequestConfig,
} from 'axios'

import { API_CONFIG, ApiError } from '@/common/configs'
import { logError, logRequest, logResponse } from './logger'

// Create Axios instance
const apiClient: AxiosInstance = axios.create({
    baseURL: API_CONFIG.BASE_URL,
    timeout: API_CONFIG.TIMEOUT,
    headers: {
        'Content-Type': 'application/json',
    },
})

// Request interceptor - Log requests
apiClient.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
        // Log request in development
        logRequest('API Request:', {
            method: config.method?.toUpperCase(),
            url: config.url,
            baseURL: config.baseURL,
            data: config.data,
        })

        return config
    },
    (error: AxiosError) => {
        logError('Request Error:', error)
        return Promise.reject(error)
    }
)

// Response interceptor - Handle responses and errors
apiClient.interceptors.response.use(
    (response: AxiosResponse) => {
        // Log successful response in development
        logResponse('API Response:', {
            status: response.status,
            data: response.data,
            url: response.config?.url,
        })

        return response
    },
    async (error: AxiosError) => {
        // Log error in development
        logError('API Error:', {
            status: error.response?.status,
            message: error.message,
            data: error.response?.data,
            url: error.config?.url,
        })

        const errorData = error.response?.data as AxiosResponse['data']

        // Create structured API error
        const apiError = new ApiError(
            errorData?.detail?.message || error.message || '不明なエラー',
            error.response?.status || 500,
            {
                code: errorData?.code,
                originalError: error,
                detail: errorData?.detail,
            }
        )

        return Promise.reject(apiError)
    }
)

// Generic API methods
export const apiMethods = {
    // GET request
    get: async <T = unknown>(
        url: string,
        config?: InternalAxiosRequestConfig
    ): Promise<T> => {
        const response = await apiClient.get(url, config)
        return response.data
    },

    // POST request
    post: async <T = unknown>(
        url: string,
        data?: unknown,
        config?: InternalAxiosRequestConfig
    ): Promise<T> => {
        const response = await apiClient.post(url, data, config)
        return response.data
    },

    // PUT request
    put: async <T = unknown>(
        url: string,
        data?: unknown,
        config?: InternalAxiosRequestConfig
    ): Promise<T> => {
        const response = await apiClient.put(url, data, config)
        return response.data
    },

    // PATCH request
    patch: async <T = unknown>(
        url: string,
        data?: unknown,
        config?: InternalAxiosRequestConfig
    ): Promise<T> => {
        const response = await apiClient.patch(url, data, config)
        return response.data
    },

    // DELETE request
    delete: async <T = unknown>(
        url: string,
        config?: InternalAxiosRequestConfig
    ): Promise<T> => {
        const response = await apiClient.delete(url, config)
        return response.data
    },
}

export default apiClient
