import { logWarn } from '@/common/utils/logger'
import ja from '@/i18n/locales/ja.json'

/**
 * Runtime validation for translation keys
 */
export class TranslationKeyValidator {
    private static instance: TranslationKeyValidator
    private validKeys: Set<string>
    private translationObject: Record<string, unknown>

    private constructor() {
        this.translationObject = ja
        this.validKeys = new Set()
        this.generateValidKeys()
    }

    public static getInstance(): TranslationKeyValidator {
        if (!TranslationKeyValidator.instance) {
            TranslationKeyValidator.instance = new TranslationKeyValidator()
        }
        return TranslationKeyValidator.instance
    }

    /**
     * Generate all valid keys from the translation object
     */
    private generateValidKeys(): void {
        const extractKeys = (
            obj: Record<string, unknown>,
            prefix: string = ''
        ): void => {
            Object.keys(obj).forEach(key => {
                const fullKey = prefix ? `${prefix}.${key}` : key

                if (
                    typeof obj[key] === 'object' &&
                    obj[key] !== null &&
                    !Array.isArray(obj[key])
                ) {
                    // Add intermediate path as well
                    this.validKeys.add(fullKey)
                    extractKeys(obj[key] as Record<string, unknown>, fullKey)
                } else if (typeof obj[key] === 'string') {
                    // Add final translation key
                    this.validKeys.add(fullKey)
                }
            })
        }

        extractKeys(this.translationObject)
    }

    /**
     * Validate if a key exists
     */
    public validateKey(key: string): boolean {
        return this.validKeys.has(key)
    }

    /**
     * Get suggestions for similar keys (for typos)
     */
    public getSuggestions(invalidKey: string): string[] {
        const suggestions: string[] = []
        const keyParts = invalidKey.split('.')

        // Look for similar keys
        for (const validKey of this.validKeys) {
            const validParts = validKey.split('.')

            // Check if it's a similar structure
            if (validParts.length === keyParts.length) {
                let similarity = 0
                for (let i = 0; i < keyParts.length; i++) {
                    if (keyParts[i] === validParts[i]) {
                        similarity++
                    } else if (this.isSimilar(keyParts[i], validParts[i])) {
                        similarity += 0.5
                    }
                }

                // If more than half similar, suggest it
                if (similarity > keyParts.length * 0.5) {
                    suggestions.push(validKey)
                }
            }
        }

        return suggestions.slice(0, 5) // Return top 5 suggestions
    }

    /**
     * Check if two strings are similar (for typo detection)
     */
    private isSimilar(str1: string, str2: string): boolean {
        if (Math.abs(str1.length - str2.length) > 2) return false

        const longer = str1.length > str2.length ? str1 : str2
        const shorter = str1.length > str2.length ? str2 : str1

        if (longer.length === 0) return true

        const editDistance = this.levenshteinDistance(longer, shorter)
        return editDistance <= Math.max(1, Math.floor(longer.length * 0.3))
    }

    /**
     * Calculate Levenshtein distance for typo detection
     */
    private levenshteinDistance(str1: string, str2: string): number {
        const matrix = Array(str2.length + 1)
            .fill(null)
            .map(() => Array(str1.length + 1).fill(null))

        for (let i = 0; i <= str1.length; i++) matrix[0][i] = i
        for (let j = 0; j <= str2.length; j++) matrix[j][0] = j

        for (let j = 1; j <= str2.length; j++) {
            for (let i = 1; i <= str1.length; i++) {
                const indicator = str1[i - 1] === str2[j - 1] ? 0 : 1
                matrix[j][i] = Math.min(
                    matrix[j][i - 1] + 1,
                    matrix[j - 1][i] + 1,
                    matrix[j - 1][i - 1] + indicator
                )
            }
        }

        return matrix[str2.length][str1.length]
    }

    /**
     * Get all valid keys (for development)
     */
    public getAllValidKeys(): string[] {
        return Array.from(this.validKeys).sort()
    }

    /**
     * Get keys that start with a specific prefix
     */
    public getKeysWithPrefix(prefix: string): string[] {
        return Array.from(this.validKeys)
            .filter(key => key.startsWith(prefix))
            .sort()
    }
}

/**
 * Validate translation key and throw error if invalid
 */
export function validateTranslationKey(key: string): void {
    const validator = TranslationKeyValidator.getInstance()

    if (!validator.validateKey(key)) {
        const suggestions = validator.getSuggestions(key)
        let errorMessage = `❌ Invalid translation key: "${key}"`

        if (suggestions.length > 0) {
            errorMessage += `\n💡 Did you mean one of these?\n   ${suggestions.map(s => `"${s}"`).join('\n   ')}`
        }

        errorMessage += `\n\n🔍 Available keys starting with "${key.split('.')[0]}":`
        const prefixKeys = validator.getKeysWithPrefix(key.split('.')[0])
        if (prefixKeys.length > 0) {
            errorMessage += `\n   ${prefixKeys
                .slice(0, 10)
                .map(s => `"${s}"`)
                .join('\n   ')}`
            if (prefixKeys.length > 10) {
                errorMessage += `\n   ... and ${prefixKeys.length - 10} more`
            }
        } else {
            errorMessage += `\n   No keys found with prefix "${key.split('.')[0]}"`
        }

        throw new Error(errorMessage)
    }
}

/**
 * Validate key with warnings instead of errors (for development)
 */
export function validateTranslationKeyWithWarning(key: string): void {
    try {
        validateTranslationKey(key)
    } catch (error: unknown) {
        if (error instanceof Error) {
            logWarn(error.message)
        }
    }
}
