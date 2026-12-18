// Punto de entrada del frontend: aquí se arranca React y se pinta la app dentro del div 'root' del index.html.
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
// Estilos globales (se aplican a toda la página).
import './index.css'
// Componente principal de la app.
import App from './App.jsx'

import { BrowserRouter } from 'react-router-dom'

// Buscamos el div con id='root' y le decimos a React que dibuje ahí la aplicación.
createRoot(document.getElementById('root')).render(
  // StrictMode es un modo de desarrollo que avisa de posibles fallos 
  // (por ejemplo, ejecuta los efectos dos veces para detectarlos). 
  // En producción no hace nada.
  <StrictMode>
    {/* BrowserRouter vigila la URL del navegador para que React sepa qué pantalla toca */}
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
)
