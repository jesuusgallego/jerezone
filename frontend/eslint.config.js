// Configuración de ESLint: una herramienta que revisa el código JavaScript y avisa de errores o malas prácticas (se lanza con npm run lint).
import js from '@eslint/js'
import globals from 'globals'
import reactHooks from 'eslint-plugin-react-hooks'
import reactRefresh from 'eslint-plugin-react-refresh'
import { defineConfig, globalIgnores } from 'eslint/config'

export default defineConfig([
  // No revisamos la carpeta dist (es el resultado de compilar, no es código nuestro).
  globalIgnores(['dist']),
  {
    // Estas reglas se aplican a todos los archivos .js y .jsx.
    files: ['**/*.{js,jsx}'],
    // Conjuntos de reglas ya hechas: las recomendadas de JavaScript, las de los hooks de React (useState, useEffect...)
    // y las de React Refresh (para que la recarga en caliente de Vite funcione bien).
    extends: [
      js.configs.recommended,
      reactHooks.configs.flat.recommended,
      reactRefresh.configs.vite,
    ],
    // globals.browser = le dice que el código corre en un navegador (así no se queja de window, document, fetch...).
    // ecmaFeatures.jsx = permite escribir JSX.
    languageOptions: {
      globals: globals.browser,
      parserOptions: { ecmaFeatures: { jsx: true } },
    },
  },
])
