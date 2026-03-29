import * as React from 'react'
import { cn } from '@/common/utils'

type TextareaProps = React.TextareaHTMLAttributes<HTMLTextAreaElement> & {
    hasError?: boolean
    errorMessage?: string
}

const Textarea = React.forwardRef<HTMLTextAreaElement, TextareaProps>(
    ({ className, hasError = false, errorMessage, ...props }, ref) => {
        return (
            <div className="space-y-1">
                <textarea
                    className={cn(
                        'flex min-h-[100px] w-full rounded-md border bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-50 resize-none',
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
Textarea.displayName = 'Textarea'

export { Textarea }
