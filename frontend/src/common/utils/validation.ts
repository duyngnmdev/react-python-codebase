/**
 * Common validation utilities
 */

/**
 * Validates if a string is a valid UUID (v4 format)
 */
export const isValidUUID = (value: string | undefined | null): boolean => {
    if (!value || typeof value !== 'string') {
        return false
    }

    const trimmedValue = value.trim()
    if (trimmedValue === '') {
        return false
    }

    const uuidRegex =
        /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i
    return uuidRegex.test(trimmedValue)
}

/**
 * Validates if a string is a valid email address
 */
export const isValidEmail = (email: string | undefined | null): boolean => {
    if (!email || typeof email !== 'string') {
        return false
    }

    const trimmedEmail = email.trim()
    if (trimmedEmail === '') {
        return false
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    return emailRegex.test(trimmedEmail)
}

/**
 * Validates if a string is not empty or just whitespace
 */
export const isNotEmpty = (value: string | undefined | null): boolean => {
    return (
        value !== null &&
        value !== undefined &&
        value?.toString()?.trim() !== ''
    )
}

/**
 * Validates if a number is within a specified range
 */
export const isInRange = (value: number, min: number, max: number): boolean => {
    return value >= min && value <= max
}

/**
 * Validates if a string length is within specified limits
 */
export const isValidLength = (
    value: string | undefined | null,
    minLength: number,
    maxLength: number
): boolean => {
    if (!value || typeof value !== 'string') {
        return minLength === 0
    }

    const length = value.length
    return length >= minLength && length <= maxLength
}

/**
 * Validates if a string contains only numeric characters
 */
export const isNumeric = (value: string | undefined | null): boolean => {
    if (!value || typeof value !== 'string') {
        return false
    }

    const trimmedValue = value.trim()
    if (trimmedValue === '') {
        return false
    }

    return /^\d+$/.test(trimmedValue)
}
