import { env, isMultilingualEnabled, logError } from '@/common/utils'
import {
    validateTranslationKey,
    validateTranslationKeyWithWarning,
} from '@/i18n/validator'
import { useTranslation } from 'react-i18next'

// Type for translation options
type TranslationOptions = Record<string, unknown> | undefined
export type TFunction = (key: string, options?: TranslationOptions) => string

export const useI18n = () => {
    const { t: originalT, i18n } = useTranslation()
    const multilingualEnabled = isMultilingualEnabled()
    const isDev = env.IS_DEV

    // Enhanced translation function with validation
    const t = (key: string, options?: TranslationOptions): string => {
        // Validate key in development mode
        if (isDev) {
            try {
                validateTranslationKey(key)
            } catch (error) {
                logError('Translation error:', error)
                return key
            }
        }

        const result = originalT(key, options)
        return typeof result === 'string' ? result : key
    }

    // Safe translation function that shows warnings instead of errors
    const tSafe = (key: string, options?: TranslationOptions): string => {
        if (isDev) {
            validateTranslationKeyWithWarning(key)
        }
        const result = originalT(key, options)
        return typeof result === 'string' ? result : key
    }

    const changeLanguage = (language: string) => {
        // Only allow language changes if multilingual is enabled
        if (multilingualEnabled) {
            i18n.changeLanguage(language)
        }
    }

    const currentLanguage = i18n.language

    const languages = [{ code: 'ja', name: t('language.japanese'), flag: '🇯🇵' }]

    return {
        t, // Validated translation function
        tSafe, // Translation function with warnings only
        text: t, // For backward compatibility
        changeLanguage,
        currentLanguage,
        languages,
        isLoading: !i18n.isInitialized,
        isMultilingualEnabled: multilingualEnabled,

        // Development utilities
        ...(isDev && {
            // Direct access to validator for debugging
            validateKey: validateTranslationKey,
            validateKeyWithWarning: validateTranslationKeyWithWarning,
        }),
    }
}
