// Fila de eventos de la agenda
import { ArrowRight } from "lucide-react";
import TarjetaEvento from "./TarjetaEvento";
import "./CarrilCategoria.css"

function CarrilCategoria({ nombre, eventos, enRejilla, alElegir }){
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
            </div>

            {/* Los eventos aparecen en fila normalmente, y en rejilla si solo
            hay una categoría */}
            <div className={enRejilla ? "carril-rejilla" : "carril-tira"}>
                {eventos.map((evento) => (
                    <TarjetaEvento key={evento.id} evento={evento} />
                ))}
            </div>
        </section>
    );
}

export default CarrilCategoria;