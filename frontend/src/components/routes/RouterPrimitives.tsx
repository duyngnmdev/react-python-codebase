import { Button } from '@/components/ui'

export const Loading = () => (
    <div className="flex h-screen w-full items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
    </div>
)

export const ErrorBoundary = () => (
    <div className="flex h-screen w-full flex-col items-center justify-center gap-4">
        <h1 className="text-2xl font-bold">Something went wrong!</h1>
        <Button onClick={() => window.location.reload()}>Reload Page</Button>
    </div>
)
