import js from '@eslint/js'
import tseslint from 'typescript-eslint'
import reactPlugin from 'eslint-plugin-react'
import reactHooksPlugin from 'eslint-plugin-react-hooks'
import reactRefreshPlugin from 'eslint-plugin-react-refresh'
import globals from 'globals'

export default [
    {
        ignores: ['dist/**', 'node_modules/**', 'aista-frontend/**'],
    },
    js.configs.recommended,
    ...tseslint.configs.recommended,
    {
        files: ['**/*.{ts,tsx}'],
        ignores: ['*.config.js', '*.config.ts', 'vite.config.ts'],
        languageOptions: {
            parser: tseslint.parser,
            parserOptions: {
                ecmaVersion: 2020,
                sourceType: 'module',
                ecmaFeatures: {
                    jsx: true,
                },
            },
            globals: {
                ...globals.browser,
                document: 'readonly',
                window: 'readonly',
                navigator: 'readonly',
                localStorage: 'readonly',
                sessionStorage: 'readonly',
                console: 'readonly',
                crypto: 'readonly',
                TextEncoder: 'readonly',
                TextDecoder: 'readonly',
                Uint8Array: 'readonly',
                atob: 'readonly',
                btoa: 'readonly',
                setTimeout: 'readonly',
                clearTimeout: 'readonly',
                React: 'readonly',
            },
        },
        plugins: {
            react: reactPlugin,
            'react-hooks': reactHooksPlugin,
            'react-refresh': reactRefreshPlugin,
        },
        rules: {
            // React rules
            'react/jsx-uses-react': 'error',
            'react/jsx-uses-vars': 'error',
            'react/no-unescaped-entities': 'error',
            'react/react-in-jsx-scope': 'off',
            'react/jsx-props-no-spreading': 'off',
            'react/require-default-props': 'off',
            'react/button-has-type': 'off',
            'react-hooks/rules-of-hooks': 'error',
            'react-hooks/exhaustive-deps': 'warn',

            // Console rules
            'no-console': ['error'],
            'no-restricted-syntax': [
                'error',
                {
                    selector:
                        "CallExpression[callee.object.name='console'][callee.property.name='log']",
                    message:
                        "Use logger.log() instead of console.log(). Import from '@/common/utils/logger'",
                },
                {
                    selector:
                        "CallExpression[callee.object.name='console'][callee.property.name='error']",
                    message:
                        "Use logger.logError() instead of console.error(). Import from '@/common/utils/logger'",
                },
                {
                    selector:
                        "CallExpression[callee.object.name='console'][callee.property.name='warn']",
                    message:
                        "Use logger.logWarn() instead of console.warn(). Import from '@/common/utils/logger'",
                },
            ],

            // TypeScript rules
            'no-unused-vars': 'off',
            '@typescript-eslint/no-unused-vars': [
                'warn',
                {
                    varsIgnorePattern: '^_|^React$',
                    argsIgnorePattern: '^_',
                    caughtErrorsIgnorePattern: '^_',
                    destructuredArrayIgnorePattern: '^_',
                    ignoreRestSiblings: true,
                    args: 'none',
                },
            ],
            '@typescript-eslint/explicit-module-boundary-types': 'off',
            '@typescript-eslint/no-explicit-any': 'warn',

            // React Refresh
            'react-refresh/only-export-components': [
                'warn',
                { allowConstantExport: true },
            ],
        },
        settings: {
            react: {
                version: 'detect',
            },
        },
    },
    // Node.js files configuration
    {
        files: ['**/*.js'],
        languageOptions: {
            ecmaVersion: 2020,
            sourceType: 'module',
            globals: {
                ...globals.node,
                module: 'readonly',
                exports: 'readonly',
                require: 'readonly',
                __dirname: 'readonly',
                __filename: 'readonly',
                global: 'readonly',
                process: 'readonly',
                Buffer: 'readonly',
            },
        },
        rules: {
            'no-console': 'off',
        },
    },
]
