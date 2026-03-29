import { cn } from '@/common/utils'
import { AlertTriangle, CheckCircle2, Info, XCircle } from 'lucide-react'
import toast, { type ToastOptions } from 'react-hot-toast'

/**
 * Toast variant types
 */
export type ToastVariant = 'success' | 'error' | 'warning' | 'info'

/**
 * Custom toast options
 */
export interface CustomToastOptions extends ToastOptions {
    variant?: ToastVariant
}

/**
 * Base toast function with custom styling
 */
const createToast = (
    message: string,
    variant: ToastVariant,
    options?: ToastOptions
) => {
    const variantClasses = {
        success: 'bg-green-100 text-green-500 border border-green-500',
        error: 'bg-red-100 text-red-500 border border-red-500',
        warning: 'bg-amber-100 text-amber-500 border border-amber-500',
        info: 'bg-blue-100 text-blue-500 border border-blue-500',
    }

    const iconMap = {
        success: CheckCircle2,
        error: XCircle,
        warning: AlertTriangle,
        info: Info,
    }

    const Icon = iconMap[variant]

    return toast(
        t => (
            <div
                className={cn(
                    'flex items-center gap-3 rounded-lg px-4 py-3 text-sm font-medium shadow-lg max-w-md cursor-pointer relative',
                    variantClasses[variant]
                )}
                onClick={() => toast.dismiss(t.id)}
            >
                <Icon size={20} className="shrink-0" />
                <span className="flex-1">{message}</span>
            </div>
        ),
        {
            duration: options?.duration || 4000,
            position: options?.position || 'bottom-right',
            ...options,
        }
    )
}

/**
 * Success toast (green)
 */
export const toastSuccess = (
    message: string,
    options?: ToastOptions
): string => {
    return createToast(message, 'success', options)
}

/**
 * Error toast (red)
 */
export const toastError = (message: string, options?: ToastOptions): string => {
    return createToast(message, 'error', options)
}

/**
 * Warning toast (yellow)
 */
export const toastWarning = (
    message: string,
    options?: ToastOptions
): string => {
    return createToast(message, 'warning', options)
}

/**
 * Info toast (blue)
 */
export const toastInfo = (message: string, options?: ToastOptions): string => {
    return createToast(message, 'info', options)
}

/**
 * Main toast function with variant support
 */
export const toastMessage = (
    message: string,
    options?: CustomToastOptions
): string => {
    const variant = options?.variant || 'info'
    const { variant: _, ...restOptions } = options || {}

    return createToast(message, variant, restOptions)
}

/**
 * Export default toast for backward compatibility
 */
export { toast }

/**
 * Export all toast functions as default object
 */
export default {
    success: toastSuccess,
    error: toastError,
    warning: toastWarning,
    info: toastInfo,
    message: toastMessage,
    toast,
    dismiss: toast.dismiss,
    remove: toast.remove,
    promise: toast.promise,
    loading: toast.loading,
}
