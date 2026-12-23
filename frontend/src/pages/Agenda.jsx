// Pantalla de la agenda pública, fila de eventos por categoría
import { useEffect, useState } from "react";
import { obtenerEventos } from "../api";
import CarrilCategoría from "../components/CarrilCategoria";
import FiltroCategorias from "../components/FiltroCategorias";

// Fecha opcional escrita en la barra de direcciones
const desde = new URLSearchParams(window.location.search).get("desde");

// Orden en el que salen las categorías
const ORDEN_CATEGORIAS = [
  "Zambombas", "Flamenco", "Caballos", "Música", "Teatro", "Infantil",
  "Vino y gastronomía", "Exposiciones", "Deportes", "Otros",
];

function Agenda(){
  // null significa que la API todavía no ha contestado
  const [eventos, setEventos] = useState(null);
  const [error, setError] = useState("");

  // null significa todas las categorías; si no es asi, el nombre de la
  // categoría elegida
  const [categoria, setCategoria] = useState(null);

  // Categorías que tienen algún evento, ya ordenadas
  // Mientras sea null se usa una lista vacía
  const categorias = ORDEN_CATEGORIAS.filter((nombre) =>
  (eventos ?? []).some((e) => e.categoria.nombre === nombre));

  // Una fila por categoría. Si hay una seleccionada, se muestra esa
  const carriles = categorias
    .filter((nombre) => categoria === null || nombre === categoria)
    .map((nombre) => ({
      nombre,
      eventos: eventos.filter((e) => e.categoria.nombre === nombre),
    }));

  // Pedimos los eventos una vez, al cargar la pantalla
  useEffect(() => {
    obtenerEventos(desde)
    .then(setEventos)
    .catch(() => setError("No se han podido cargar los eventos"));
  }, []);

  return (
    <>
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

        {eventos?.length === 0 && <p>No hay próximos eventos</p>}

        {carriles.map((carril) => (
          <CarrilCategoría
            key={carril.nombre}
            nombre={carril.nombre}
            eventos={carril.eventos}
            enRejilla={categoria !== null}
            alElegir={() => setCategoria(carril.nombre)}
          />
        ))}
    </>
  );
}

export default Agenda;