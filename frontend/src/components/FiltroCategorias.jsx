// Fila de botones para filtrar la agenda por categoria
import "./FiltroCategorias.css";
import { Drum, Ellipsis, Guitar, Image as IconoCuadro, LayoutGrid, Music,
    Smile, Ticket, Trophy, Wine } from "lucide-react";
import herradura from "../assets/herradura.svg";

// La herradura es una imagen, así que la envolvemos en un componente
// pequeño para poder usarla iugal que los demás iconos
function IconoHerradura(){
    // alt vacio porque es decorativa, el botón ya tiene su nombre
    return <img src={herradura} width={20} height={20} alt="" />
}

// Icono de cada categoría
const ICONOS = {
    "Zambombas": Drum,
    "Flamenco": Guitar,
    "Caballos": IconoHerradura,
    "Música": Music,
    "Teatro": Ticket,
    "Infantil": Smile,
    "Vino y gastronomía": Wine,
    "Exposiciones": IconoCuadro,
    "Deportes": Trophy,
    "Otros": Ellipsis,
};

// Botón de filtro. Lo separamos para no tener el mismo código repetido
function BotonFiltro({nombre, Icono, activo, alPulsar}){
    return(
        // Como no hay texto, aria-label lo nombra para los
        // lectores de pantalla y title lo muestra al pasar
        // el ratón por encima
        <button aria-label={nombre} title={nombre} aria-pressed={activo} onClick={alPulsar}>
            <Icono size={20} strokeLinecap="square" strokeLinejoin="miter" aria-hidden="true" />
        </button>
    );
}

function FiltroCategorias({ categorias, seleccionada, alCambiar }){
    return (
        <nav className="filtros" aria-label="Filtrar por categoría">
            {/* null significa "sin filtro", es decir, se ven todos los eventos*/}
            <BotonFiltro
                nombre="Todas"
                Icono={LayoutGrid}
                activo={seleccionada === null}
                alPulsar={() => alCambiar(null)}
            />

            {categorias.map((nombre) => (
                // El nombre no se repite por lo que hace de key
                <BotonFiltro
                    key={nombre}
                    nombre={nombre}
                    Icono={ICONOS[nombre]}
                    activo={seleccionada === nombre}
                    alPulsar={() => alCambiar(nombre)}
                />
            ))}
        </nav>
    );
}

export default FiltroCategorias;