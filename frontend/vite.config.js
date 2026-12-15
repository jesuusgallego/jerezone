// Configuración de Vite, la herramienta que arranca el servidor de desarrollo (npm run dev) y empaqueta el frontend (npm run build).
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Exportamos la configuración.
// https://vite.dev/config/
export default defineConfig({
  // Plugins que usa Vite. Aquí solo el de React: hace que Vite entienda JSX y recargue la página al guardar (HMR).
  plugins: [react()],
})
