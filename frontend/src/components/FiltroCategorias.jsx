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
function BotonFiltro({nombre, Icono, total, activo, alPulsar}){
    return(
        // En el móvil solo se ve el icono, así que aria-label lo nombra
        // para los lectores de pantalla y title lo muestra con el ratón
        <button aria-label={nombre} title={nombre} aria-pressed={activo} onClick={alPulsar}>
            <Icono size={20} strokeLinecap="square" strokeLinejoin="miter" aria-hidden="true" />
            {/* Estos dos textos solo se ven en escritorio */}
            <span className="filtro-nombre">{nombre}</span>
            <span className="filtro-total">{total}</span>
        </button>
    );
}

function FiltroCategorias({categorias, total, seleccionada, alCambiar}){
    return (
        <nav className="filtros" aria-label="Filtrar por categoría">
            {/* Título del lateral en escritorio */}
            <span className="filtros-titulo">Categorías</span>

            {/* null significa "sin filtro", es decir, se ven todos los eventos */}
            <BotonFiltro
                nombre="Todas"
                Icono={LayoutGrid}
                total={total}
                activo={seleccionada === null}
                alPulsar={() => alCambiar(null)}
            />

            {categorias.map(({nombre, eventos}) => (
                // El nombre no se repite por lo que hace de key
                <BotonFiltro
                    key={nombre}
                    nombre={nombre}
                    Icono={ICONOS[nombre]}
                    total={eventos.length}
                    activo={seleccionada === nombre}
                    alPulsar={() => alCambiar(nombre)}
                />
            ))}
        </nav>
    );
}

export default FiltroCategorias;