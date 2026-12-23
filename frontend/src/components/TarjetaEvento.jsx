// Tarjeta de un evento: su foto y debajo el título y lugar

import { useState } from "react";
import { Link } from "react-router-dom";
import { formatoDiaMes, formatoHora } from "../formato";
import "./TarjetaEvento.css"

function TarjetaEvento({evento}){
    // Las sesiones ya vienen ordenadas, así que la primera es la más cercana
    const proxima = evento.sesiones[0];
    const inicio = new Date(proxima.fecha_inicio);

    // Si la foto no carga la quitamos
    const [fotoRota, setFotoRota] = useState(false);

    // En curso: ya ha empezado y todavía no ha terminado
    // Si no hay fecha de fin no lo podemos saber
    const ahora = new Date();
    const enCurso = proxima.fecha_fin !== null
        && inicio <= ahora
        && ahora < new Date(proxima.fecha_fin);

      return (
        <article className="tarjeta">
            {/* Toda la tarjeta es un enlace a la ventana de detalle */}
            <Link to={`/eventos/${evento.id}`} className="tarjeta-enlace">
                {/* El hueco sale siempre, así todas las tarjetas quedan iguales */}
                <div className="tarjeta-foto">
                    {evento.url_imagen && !fotoRota && (
                        <img src={evento.url_imagen} alt={evento.texto_alt_imagen ?? ""} loading="lazy" 
                        onError={() => setFotoRota(true)}/>
                    )}
                    <span className="etiqueta">
                        {formatoDiaMes.format(inicio)} · {formatoHora.format(inicio)}
                    </span>
                    {enCurso && <span className="etiqueta en-curso">En curso</span>}
                    {evento.origen === "ayuntamiento" && <span className="etiqueta oficial">Oficial</span>}
                </div>
                <h3>{evento.titulo}</h3>
                <p>{evento.lugar.nombre}</p>
            </Link>
        </article>
    );
}

export default TarjetaEvento;