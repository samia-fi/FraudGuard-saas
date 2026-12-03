# React + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and [`typescript-eslint`](https://typescript-eslint.io) in your project.

## FraudGuard API URL configuration

The frontend requires `VITE_API_BASE_URL` before it can load the API client. It
must be an absolute `http://` or `https://` API origin. The client rejects a
missing value, credentials, paths, query strings, and fragments rather than
silently selecting a backend.

### Isolated E2E

Copy `.env.example` to `.env.local` in this directory. The example explicitly
targets the isolated API at `http://127.0.0.1:8001`.

### Local development

When intentionally using the API published by the root development Compose
configuration, explicitly set:

```dotenv
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Port 8000 is not selected by the frontend automatically. Choose the API origin
that matches the environment you deliberately started, then restart Vite so it
loads the selected environment value.

### Starting Vite with a one-session value

PowerShell example for the isolated E2E API:

```powershell
$env:VITE_API_BASE_URL = "http://127.0.0.1:8001"
npm run dev -- --host localhost --port 5173 --strictPort
```

Vite variables are compiled into browser-visible code. Use this variable only
for the public API origin; never place credentials, tokens, or other secrets in
any `VITE_*` variable.
