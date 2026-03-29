import React from 'react'

import { FormItemContext } from '@/hooks'
import { cn } from '@/common/utils'

export const FormItem = React.forwardRef<
    HTMLDivElement,
    React.HTMLAttributes<HTMLDivElement>
>(({ className, ...props }, ref) => {
    const id = React.useId()

    return (
        <FormItemContext.Provider value={{ id }}>
            <div
                ref={ref}
                className={cn('flex flex-col space-y-2', className)}
                {...props}
            />
        </FormItemContext.Provider>
    )
})

FormItem.displayName = 'FormItem'
