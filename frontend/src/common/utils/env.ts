export const env = {
    APP_LANGUAGE: import.meta.env.VITE_APP_LANGUAGE as string,
    APP_MULTILINGUAL_ENABLED: import.meta.env
        .VITE_APP_MULTILINGUAL_ENABLED as string,
    API_BASE_URL: import.meta.env.VITE_API_BASE_URL as string,
    IS_DEV: import.meta.env.DEV,
    IS_PROD: import.meta.env.PROD,
} as const
