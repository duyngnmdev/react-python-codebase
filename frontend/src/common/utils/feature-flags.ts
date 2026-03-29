/**
 * Feature flags utility
 * Checks environment variables to enable/disable features
 */

import { env } from './env'

/**
 * Check if multilingual feature is enabled
 * @returns boolean - true if multilingual is enabled, false otherwise
 */
export const isMultilingualEnabled = (): boolean => {
    const enabled = env.APP_MULTILINGUAL_ENABLED

    // Convert string to boolean
    // Accepts: 'true', '1', 'yes', 'on' (case insensitive) as true
    // Everything else is false
    if (typeof enabled === 'string') {
        return ['true', '1', 'yes', 'on'].includes(enabled.toLowerCase())
    }

    // Default to false if not set
    return false
}

/**
 * Get the default language when multilingual is disabled
 * @returns string - language code (defaults to 'ja' if not set)
 */
export const getDefaultLanguage = (): string => {
    return env.APP_LANGUAGE || 'ja'
}

/**
 * Check if feature flags are in development mode
 * @returns boolean
 */
export const isFeatureFlagDebugMode = (): boolean => {
    return env.IS_DEV
}
