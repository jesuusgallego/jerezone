// Pantalla de la agenda pública, fila de eventos por categoría
import { useEffect, useState } from "react";
import { obtenerEventos } from "../api";
import { calcularRango, filtrarPorRango } from "../dias";
import CarrilCategoria from "../components/CarrilCategoria";
import FiltroCategorias from "../components/FiltroCategorias";
import SelectorDias from "../components/SelectorDias";
import "./Agenda.css";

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

  // Botón de día elegido, al entrar se ve lo de día de hoy
  const [dia, setDia] = useState("Hoy");

  // null significa todas las categorías; si no es asi, el nombre de la
  // categoría elegida
  const [categoria, setCategoria] = useState(null);

  // EL momento actual. Si hay fecha en la barra, hacemos como
  // si fuera ese día
  const ahora = desde ? new Date(`${desde}T00:00`) : new Date();

  // Eventos de los días elegidos. Categorías y filas salen de aquí
  const delDia = filtrarPorRango(eventos ?? [], calcularRango(dia, ahora));

  // Categorías que tienen algún evento, ya ordenadas
  const categorias = ORDEN_CATEGORIAS
    .map((nombre) => ({
      nombre,
      eventos: delDia.filter((e) => e.categoria.nombre === nombre),
    }))
    .filter((c) => c.eventos.length > 0);

  // Filas que se pintan: todas, o solo la de la categoría elegida
  const carriles = categorias.filter(
    (c) => categoria === null || c.nombre === categoria);

  // Al cambiar de día volvermos a "Todas", porque la categoría elegida
  // puede que no tenga eventos ese día
  function cambiarDia(nuevoDia){
    setDia(nuevoDia);
    setCategoria(null);
  }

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
          <div className="agenda">
            {/* Días y categorías. En el móvil van juntos arriba */}
            <div className="barra-filtros">
              <SelectorDias seleccionado={dia} alCambiar={cambiarDia} />
              <FiltroCategorias
                categorias={categorias}
                total={delDia.length}
                seleccionada={categoria}
                alCambiar={setCategoria}
              />
            </div>

            {/* Las filas de eventos */}
            <div>
              {delDia.length === 0 && <p>No hay eventos en la fecha seleccionada</p>}

              {carriles.map((carril) => (
                <CarrilCategoria
                  key={carril.nombre}
                  nombre={carril.nombre}
                  eventos={carril.eventos}
                  enRejilla={categoria !== null}
                  alElegir={() => setCategoria(carril.nombre)}
                />
              ))}
            </div>
          </div>
        )}
    </>
  );
}

export default Agenda;