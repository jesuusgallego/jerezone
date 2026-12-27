// Fila de eventos de la agenda
import { ArrowRight, ChevronLeft, ChevronRight } from "lucide-react";
import { useRef } from "react";
import TarjetaEvento from "./TarjetaEvento";
import "./CarrilCategoria.css"

// Píxeles que avanza la fila con cada pulsación
const PASO = 460;

function CarrilCategoria({ nombre, eventos, enRejilla, alElegir }){
    // Referenecia a la tira de tarjetas, para poder moverla desde las flechas
    const tira = useRef(null);

    // direccion vale -1 o 1, hacia atrás o adelante respectivamente
    function desplazar(direccion){
        tira.current.scrollBy({left: direccion * PASO});
    }

    return (
        <section className="carril">
            <div className="carril-cabecera">
                <h2>{nombre}</h2>
                {/* Línea de decoración */}
                <span className="carril-linea" aria-hidden="true"></span>
                {/* Número de eventos, al pulsarlo se ven solo los de esta categoría */}
                <button className="carril-total" onClick={alElegir} aria-label={`Ver todo ${nombre}`}>
                    {eventos.length}
                    <ArrowRight size={14} aria-hidden="true" />
                </button>
                {/* En rejilla no hay nada que deslizar, así que no hay flechas */}
                {!enRejilla && (
                    <>
                        <button className="carril-flecha" onClick={() => desplazar(-1)} aria-label={`Anteriores de ${nombre}`}>
                            <ChevronLeft size={16} strokeWidth={3} aria-hidden="true" />
                        </button>
                        <button className="carril-flecha" onClick={() => desplazar(1)} aria-label={`Siguientes de ${nombre}`}>
                            <ChevronRight size={16} strokeWidth={3} aria-hidden="true" />
                        </button>
                    </>
                )}
            </div>

            {/* Los eventos aparecen en fila normalmente, y en rejilla si solo
            hay una categoría */}
            <div ref={tira} className={enRejilla ? "carril-rejilla" : "carril-tira"}>
                {eventos.map((evento) => (
                    <TarjetaEvento key={evento.id} evento={evento} />
                ))}
            </div>
        </section>
    );
}

export default CarrilCategoria;