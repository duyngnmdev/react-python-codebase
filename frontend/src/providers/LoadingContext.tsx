import { createContext } from 'react'

export interface ILoadingContext {
    isLoading: boolean
    showLoading: (color?: string) => void
    hideLoading: () => void
}

export const LoadingContext = createContext<ILoadingContext | undefined>(
    undefined
)
