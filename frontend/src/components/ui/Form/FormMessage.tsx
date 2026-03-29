import React from 'react'

import { useFormField } from '@/hooks'
import { cn } from '@/common/utils'

export const FormMessage = React.forwardRef<
    HTMLParagraphElement,
    React.HTMLAttributes<HTMLParagraphElement> & {
        fieldNames?: string[]
        messageIndex?: number
    }
>(({ className, children, fieldNames, messageIndex = 0, ...props }, ref) => {
    const { error, formMessageId } = useFormField()
    const body = error?.message ? String(error.message) : children

    if (!body) {
        return null
    }
    return (
        <p
            ref={ref}
            id={formMessageId}
            className={cn('!mt-1 !mb-0 !text-sm text-red-500', className)}
            {...props}
        >
            {body}
        </p>
    )
})

FormMessage.displayName = 'FormMessage'
