// Componente principal, por ahora es la agenda pública
import { useEffect, useState } from "react";
import { obtenerEventos } from "./api";
import TarjetaEvento from "./components/TarjetaEvento";
import FiltroCategorias from "./components/FiltroCategorias";

// Fecha opcional escrita en la barra de direcciones
const desde = new URLSearchParams(window.location.search).get("desde");

function App(){
  // null significa que la API todavía no ha contestado
  const [eventos, setEventos] = useState(null);
  const [error, setError] = useState("");

  // null significa todas las categorías; si no es asi, el nombre de la
  // categoría elegida
  const [categoria, setCategoria] = useState(null);

  // Nombres de categoría sin repetir
  // Mientras eventos es null usamos una lista vacía
  const categorias = [...new Set((eventos ?? []).map((e) => e.categoria.nombre))];

  // Si hay una categoría elegida nos quedamos solo con esos eventos
  const eventosVisibles = categoria ? eventos.filter((e) => e.categoria.nombre === categoria)
    : eventos;

  // Pedimos los eventos una vez, al cargar la pantalla
  useEffect(() => {
    obtenerEventos(desde)
    .then(setEventos)
    .catch(() => setError("No se han podido cargar los eventos"));
  }, []);

  // <> </> agrupa la cabcera y el contenido sin crear un div de más
  return (
    <>
      <header className="cabecera">
        <h1><img src="/jerezone-wordmark.svg" alt="JereZone" /></h1>
        <p>Qué hacer en Jerez</p>
      </header>
      <main>
        {error && <p>{error}</p>}
        {!error && eventos === null && <p>Cargando eventos...</p>}

        {/* Los botones solo salen cuando ya hay eventos */}
        {eventos && (
          <FiltroCategorias
            categorias={categorias}
            seleccionada={categoria}
            alCambiar={setCategoria}
          />
        )}

        {eventosVisibles?.length === 0 && <p>No hay próximos eventos</p>}
        <div className="lista">
          {eventosVisibles?.map((evento) => (
            <TarjetaEvento key={evento.id} evento={evento} />
          ))}
        </div>
      </main>
    </>
  );
}

export default App;