import { cn } from '@/common/utils'
import { Loader2 } from 'lucide-react'

export const Loading = ({ className }: { className?: string }) => {
    return (
        <div
            className={cn(
                'flex items-center justify-center size-full py-10',
                className
            )}
        >
            <Loader2 className="size-10 animate-spin text-primary" />
        </div>
    )
}
