import { useCallback } from 'react'
import type { ToastOptions } from 'react-hot-toast'
import {
    toastSuccess,
    toastError,
    toastWarning,
    toastInfo,
    toastMessage,
    type CustomToastOptions,
} from './Toast'

/**
 * Hook for toast notifications
 */
export const useToast = () => {
    const successToast = useCallback(
        (message: string, options?: ToastOptions) => {
            return toastSuccess(message, options)
        },
        []
    )

    const errorToast = useCallback(
        (message: string, options?: ToastOptions) => {
            return toastError(message, options)
        },
        []
    )

    const warningToast = useCallback(
        (message: string, options?: ToastOptions) => {
            return toastWarning(message, options)
        },
        []
    )

    const infoToast = useCallback((message: string, options?: ToastOptions) => {
        return toastInfo(message, options)
    }, [])

    const messageToast = useCallback(
        (message: string, options?: CustomToastOptions) => {
            return toastMessage(message, options)
        },
        []
    )

    return {
        successToast,
        errorToast,
        warningToast,
        infoToast,
        messageToast,
    }
}
