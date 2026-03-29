# AGENTS.md — Archisider Frontend

## Commands
- **Dev**: `yarn dev` | **Build**: `yarn build` | **Lint**: `yarn lint` (fix: `yarn lint:fix`)
- **Type-check**: `yarn type-check` | **Format**: `yarn format` | **Test**: `yarn test` (Vitest)
- **TDD**: Use superpowers:test-driven-development — write failing test first, then minimal code.

## Architecture
React 19 + TypeScript SPA. Vite bundler, Tailwind CSS v4, React Router v7, TanStack React Query, Axios, react-i18next.
- `src/pages/` — route pages; `src/features/` — feature modules; `src/components/` — shared UI (Radix-based shadcn pattern)
- `src/services/` — API layer (Axios); `src/hooks/` — custom hooks; `src/providers/` — context providers
- `src/i18n/` — internationalization; `src/types/` — shared TypeScript types; `src/common/` — utilities
- Path alias: `@/*` → `./src/*`

## Code Style
- Prettier: single quotes, no semicolons, 4-space indent, trailing commas (es5), 80 col width
- Strict TypeScript (`noUnusedLocals`, `noUnusedParameters`). Avoid `any` (eslint warns).
- **No `console.*`** — use `logger` from `@/common/utils/logger` instead.
- Prefix unused vars/args with `_`. Use `react-jsx` transform (no React import needed).
- Forms: react-hook-form + yup validation. Toasts: react-hot-toast. Icons: lucide-react.
- All user-facing strings must use i18n (`useTranslation`). An i18n compliance scanner runs on build.
- Components use functional style with TypeScript interfaces for props.
