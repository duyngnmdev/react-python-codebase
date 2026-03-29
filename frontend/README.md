# Scout Frontend - Production-Ready React Codebase

A professional, high-performance React application built with **Vite**, **React 19**, and the latest **Tailwind CSS v4**. This project is engineered for scalability, featuring a clean architecture, advanced utilities, and a stunning minimalist vibrant design.

## 🚀 Key Technologies

- **Framework:** [React 19](https://react.dev/)
- **Build Tool:** [Vite 7](https://vite.dev/)
- **Styling:** [Tailwind CSS v4](https://tailwindcss.com/) (CSS-first configuration)
- **State Management:** [TanStack Query v5](https://tanstack.com/query/latest)
- **Forms:** [React Hook Form](https://react-hook-form.com/) & [Yup](https://github.com/jquense/yup)
- **UI Components:** [Radix UI](https://www.radix-ui.com/) & [Lucide React](https://lucide.dev/)
- **Networking:** [Axios](https://axios-http.com/) with a robust API client wrapper

## ✨ Modern Features

### 🎨 Vibrant Minimalist Design

- **Tailwind v4 Setup:** Fully integrated with the new `@theme` engine.
- **Theme:** Advanced blue-purple vibrant gradient system applied via standard utility classes.
- **Professional Sidebar:** Minimalist dark-neutral (`slate-950`) navigation with sleek active indicators and glassmorphism.

### 🔐 Advanced Utility Layer

- **Encryption:** Secure AES-GCM local storage encryption using the browser's Web Crypto API.
- **Validation:** Centralized validation logic for common data types (Email, UUID, Japanese Phone Numbers, etc.).
- **Logging:** Enhanced logger with levels (`info`, `warn`, `error`, `success`) and professional console formatting.
- **Class Merging:** Custom `cn` utility for seamless Tailwind class merging.

### 🌍 Internationalization (i18n)

- Ready-to-use `i18next` integration for multi-language support.
- Language detection and structured translation files.

### 🛡️ Development Quality Tools

- **Strict Linting:** Custom ESLint configuration tailored for React 19.
- **Prettier:** Unified formatting rules for a clean and consistent codebase.
- **Git Hooks:** Ready for Husky and lint-staged integration.

## 📋 Prerequisites

- Node.js 18.x or 20.x+
- npm or yarn

## 🚀 Quick Start

### 1. Clone and Install

```bash
git clone <repository-url>
cd scout-frontend
yarn install
```

### 2. Set Up Environment

Copy the sample environment file:

```bash
cp .env.example .env
```

### 3. Run Development Server

```bash
yarn dev
```

Access the application at: `http://localhost:5173`

## 📁 Project Structure

```text
scout-frontend/
├── src/
│   ├── common/              # Shared assets and foundational logic
│   │   ├── base/            # Base components and common props
│   │   ├── configs/         # API and application configurations
│   │   ├── constants/       # Enums and immutable values
│   │   ├── routes/          # Navigation and routing definitions
│   │   └── utils/           # Advanced utility layer (Encryption, Logger, etc.)
│   ├── components/
│   │   ├── layout/          # MainLayout, Sidebar, Header
│   │   ├── ui/              # Shadcn/UI-based atom components
│   │   └── routes/          # Router primitives (Loading, Fallbacks)
│   ├── hooks/               # Custom React hooks
│   ├── i18n/                # Internationalization config
│   ├── pages/               # Page components and view logic
│   ├── providers/           # Context providers (Auth, Loading, etc.)
│   ├── services/            # API services and business logic
│   └── global.css           # Global styles and Tailwind v4 theme
├── .prettierrc              # Code formatting rules
├── tailwind.config.js       # Tailwind extensions
└── vite.config.ts           # Vite configuration
```

## 🛠️ Development Commands

| Command           | Description                           |
| :---------------- | :------------------------------------ |
| `yarn dev`        | Starts the Vite development server    |
| `yarn build`      | Builds the production bundle          |
| `yarn lint`       | Runs ESLint checks                    |
| `yarn lint:fix`   | Automatically fixes linting issues    |
| `yarn format`     | Formats the codebase with Prettier    |
| `yarn type-check` | Runs TypeScript compiler checks       |
| `yarn preview`    | Previews the production build locally |

## 🔑 Key Coding Patterns

### 🧩 Using Utilities

```tsx
import { cn, encrypt, logger } from '@/common/utils'

const MyComponent = ({ className }) => (
    <div className={cn('bg-primary p-4', className)}>Vibrant UI Element</div>
)
```

### 🌐 Adding Translations

Add your strings to `src/i18n/config.ts` or external JSON files, then use the hook:

```tsx
const { t } = useTranslation()
return <h1>{t('dashboard.title')}</h1>
```

## 🤝 Contributing

1.  Always branch from `develop`.
2.  Run `yarn format` before committing.
3.  Ensure `yarn type-check` passes for all PRs.
