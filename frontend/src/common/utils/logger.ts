/* eslint-disable no-console */
import { env } from './env'

type LogType = 'info' | 'warn' | 'error' | 'debug'

const formatLog = (type: LogType, message: string, data?: unknown) => {
    const timestamp = new Date().toISOString()
    const logPrefix = `[${timestamp}] [${type.toUpperCase()}]`

    if (data) {
        console[type](logPrefix, message, data)
    } else {
        console[type](logPrefix, message)
    }
}

export const logInfo = (message: string, data?: unknown) => {
    if (env.IS_DEV) {
        formatLog('info', message, data)
    }
}

export const logWarn = (message: string, data?: unknown) => {
    formatLog('warn', message, data)
}

export const logSuccess = (message: string, data?: unknown) => {
    if (env.IS_DEV) {
        formatLog('info', `✅ ${message}`, data)
    }
}

export const logError = (message: string, data?: unknown) => {
    formatLog('error', message, data)
}

export const logDebug = (message: string, data?: unknown) => {
    if (env.IS_DEV) {
        formatLog('debug', message, data)
    }
}

export const logRequest = (message: string, data?: unknown) => {
    if (env.IS_DEV) {
        console.groupCollapsed(`🚀 Request: ${message}`)
        // eslint-disable-next-line no-restricted-syntax
        console.log(data)
        console.groupEnd()
    }
}

export const logResponse = (message: string, data?: unknown) => {
    if (env.IS_DEV) {
        console.groupCollapsed(`✅ Response: ${message}`)
        // eslint-disable-next-line no-restricted-syntax
        console.log(data)
        console.groupEnd()
    }
}
