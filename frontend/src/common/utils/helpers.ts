import clsx from 'clsx'
import type { ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'
import type { ApiError } from '@/common/configs'

/**
 * Utility for merging Tailwind CSS classes with clsx
 */
export function cn(...inputs: ClassValue[]) {
    return twMerge(clsx(inputs))
}

/**
 * Format a duration in seconds to HH:MM:SS
 */
export const formatTimeFromSeconds = (seconds: number | undefined): string => {
    if (!seconds) return '00:00:00'

    const hours = Math.floor(seconds / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    const remainingSeconds = Math.floor(seconds % 60)

    const formatNumber = (num: number): string =>
        num.toString().padStart(2, '0')

    return `${formatNumber(hours)}:${formatNumber(minutes)}:${formatNumber(remainingSeconds)}`
}

/**
 * Smart trim for mixed language strings (collapses spaces)
 */
export const smartTrimMixed = (text: string): string => {
    if (!text) return ''
    return text.replace(/\s+/g, ' ').trim()
}

export const parseErrorMessage = (
    error: unknown,
    fallbackMessage: string
): string => {
    const errorObject = error as ApiError
    const errorMessage = errorObject?.detail?.message || errorObject?.detail
    return typeof errorMessage === 'string' ? errorMessage : fallbackMessage
}
