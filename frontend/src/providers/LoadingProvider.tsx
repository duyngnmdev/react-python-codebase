import React, { useState, useCallback, useMemo } from 'react'
import type { BaseProps } from '@/common/base'
import { Loader2 } from 'lucide-react'
import { LoadingContext } from './LoadingContext'

export const LoadingProvider: React.FC<BaseProps> = ({ children }) => {
    const [isLoading, setIsLoading] = useState(false)
    const [color, setColor] = useState<string>('primary')

    const showLoading = useCallback((loadingColor?: string) => {
        if (loadingColor) setColor(loadingColor)
        setIsLoading(true)
    }, [])

    const hideLoading = useCallback(() => {
        setIsLoading(false)
    }, [])

    const value = useMemo(
        () => ({
            isLoading,
            showLoading,
            hideLoading,
        }),
        [isLoading, showLoading, hideLoading]
    )

    return (
        <LoadingContext.Provider value={value}>
            {children}
            {isLoading && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 backdrop-blur-sm">
                    <Loader2
                        className={`h-10 w-10 animate-spin text-${color === 'white' ? 'white' : 'primary'}`}
                    />
                </div>
            )}
        </LoadingContext.Provider>
    )
}
