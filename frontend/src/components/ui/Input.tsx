import * as React from 'react'
import { cn } from '@/common/utils'

type InputProps = React.InputHTMLAttributes<HTMLInputElement> & {
    hasError?: boolean
    errorMessage?: string
}

const Input = React.forwardRef<HTMLInputElement, InputProps>(
    ({ className, type, hasError = false, errorMessage, ...props }, ref) => {
        return (
            <div className="space-y-1">
                <input
                    type={type}
                    className={cn(
                        'flex h-9 w-full rounded-md border bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-50',
                        { '!ring-red-500 !ring-1': hasError },
                        className
                    )}
                    ref={ref}
                    {...props}
                />
                {hasError && errorMessage && (
                    <p className="text-xs text-red-500">{errorMessage}</p>
                )}
            </div>
        )
    }
)
Input.displayName = 'Input'

export { Input }
