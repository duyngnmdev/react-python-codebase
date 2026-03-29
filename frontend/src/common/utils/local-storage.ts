export const LocalStorage = {
    get: (key: string) => {
        if (typeof window === 'undefined') return null
        return localStorage.getItem(key)
    },
    set: (key: string, value: string) => {
        if (typeof window === 'undefined') return
        localStorage.setItem(key, value)
    },
    remove: (key: string) => {
        if (typeof window === 'undefined') return
        localStorage.removeItem(key)
    },
    clear: () => {
        if (typeof window === 'undefined') return
        localStorage.clear()
    },
}

export const getStorageItem = LocalStorage.get
export const setStorageItem = LocalStorage.set
export const removeStorageItem = LocalStorage.remove
export const clearStorage = LocalStorage.clear
