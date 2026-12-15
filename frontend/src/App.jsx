// Componente principal de la app. De momento es una pantalla de prueba que comprueba si el frontend consigue hablar con la API (el backend).
// useState = guarda un valor que, cuando cambia, hace que el componente se vuelva a pintar.
// useEffect = ejecuta código cuando el componente aparece en pantalla (por ejemplo, para pedir datos).
import { useEffect, useState } from "react";

// Dirección de la API. Coge VITE_API_URL del entorno si existe y, si no, usa la local (127.0.0.1:8000).
// El operador ?? significa 'si lo de la izquierda es null o undefined, usa lo de la derecha'.
const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

// Un componente de React es una función que devuelve lo que hay que pintar (en JSX).
function App(){
  // estado = texto que se enseña en pantalla; setEstado = función para cambiarlo.
  // Empieza en 'Comprobando...' hasta que responda la API.
  const [estado, setEstado] = useState("Comprobando...");

  // Se ejecuta una sola vez, cuando el componente se carga (por el [] del final): hace la petición a la API.
  useEffect(() => {
    // Pedimos la ruta /health a la API (la de comprobación que hay en el backend).
    fetch(`${API_URL}/health`)
      // Cuando llega la respuesta, la convertimos de texto a JSON.
      .then((res) => res.json())
      // Si ha ido bien, mostramos que hay conexión y el estado que devuelve la API.
      .then((data) => setEstado(`API conectada: ${data.status}`))
      // Si falla (la API apagada, un error de CORS...), mostramos un mensaje de error.
      .catch(() => setEstado("No se puede conectar con la API"));
  }, []);

  // Lo que se dibuja en pantalla. Esto es JSX: parece HTML pero es JavaScript, y lo que va entre llaves {} es código de JS.
  return (
    <main>
      <h1>JereZone</h1>
      {/* Aquí se muestra el texto guardado en 'estado' (cambia solo cuando se actualiza el estado). */}
      <p>{estado}</p>
    </main>
  );
}

// Exportamos el componente para poder importarlo en main.jsx.
export default App;