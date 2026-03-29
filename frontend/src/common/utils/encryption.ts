import { logError } from './logger'

// Secure encryption using Web Crypto API with AES-GCM
const ALGORITHM = 'AES-GCM'
const KEY_LENGTH = 256
const IV_LENGTH = 12 // 96 bits for GCM

/**
 * Generate or retrieve encryption key from local storage
 */
const getEncryptionKey = async (): Promise<CryptoKey> => {
    const keyData = localStorage.getItem('__encryption_key__')

    if (keyData) {
        // Import existing key
        const keyBuffer = new Uint8Array(JSON.parse(keyData))
        return await crypto.subtle.importKey(
            'raw',
            keyBuffer,
            { name: ALGORITHM },
            false,
            ['encrypt', 'decrypt']
        )
    } else {
        // Generate new key
        const key = await crypto.subtle.generateKey(
            { name: ALGORITHM, length: KEY_LENGTH },
            true,
            ['encrypt', 'decrypt']
        )

        // Export and store key
        const exportedKey = await crypto.subtle.exportKey('raw', key)
        localStorage.setItem(
            '__encryption_key__',
            JSON.stringify(Array.from(new Uint8Array(exportedKey)))
        )

        return key
    }
}

/**
 * Encrypts a string using AES-GCM
 */
export const encrypt = async (text: string): Promise<string> => {
    try {
        const key = await getEncryptionKey()
        const iv = crypto.getRandomValues(new Uint8Array(IV_LENGTH))
        const encodedText = new TextEncoder().encode(text)

        const encryptedData = await crypto.subtle.encrypt(
            { name: ALGORITHM, iv },
            key,
            encodedText
        )

        // Combine IV and encrypted data
        const combined = new Uint8Array(iv.length + encryptedData.byteLength)
        combined.set(iv)
        combined.set(new Uint8Array(encryptedData), iv.length)

        // Convert to base64 for storage
        return btoa(String.fromCharCode(...combined))
    } catch (error) {
        logError('Encryption error:', error)
        throw new Error('Failed to encrypt data')
    }
}

/**
 * Decrypts a string using AES-GCM
 */
export const decrypt = async (encryptedText: string): Promise<string> => {
    try {
        const key = await getEncryptionKey()

        // Convert from base64
        const combined = new Uint8Array(
            atob(encryptedText)
                .split('')
                .map(char => char.charCodeAt(0))
        )

        // Extract IV and encrypted data
        const iv = combined.slice(0, IV_LENGTH)
        const encryptedData = combined.slice(IV_LENGTH)

        const decryptedData = await crypto.subtle.decrypt(
            { name: ALGORITHM, iv },
            key,
            encryptedData
        )

        return new TextDecoder().decode(decryptedData)
    } catch (error) {
        logError('Decryption error:', error)
        throw new Error('Failed to decrypt data')
    }
}
