// Pinta un evento de la agenda, tal cual lo manda la API

import { useState } from "react";

// La fecha está en español y con la hora española
const formatoFecha = new Intl.DateTimeFormat("es-ES", {
    weekday: "short",
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "Europe/Madrid",
});

// El precio está en euros con el formato español, es decir, se usa
// coma para los céntimos en vez de punto
const formatoPrecio = new Intl.NumberFormat("es-ES", {
    style: "currency",
    currency: "EUR",
});

function TarjetaEvento({evento}){
    // Las sesiones ya vienen ordenadas, así que la primera es la más cercana
    const proxima = evento.sesiones[0];
    const otrasFechas = evento.sesiones.length -1;

    // Si la foto no carga la quitamos
    const [fotoRota, setFotoRota] = useState(false);

      return (
        <article className="tarjeta">
        {/* El hueco sale siempre, así todas las tarjetas quedan iguales */}
            <div className="tarjeta-foto">
                {evento.url_imagen && !fotoRota && (
                    <img src={evento.url_imagen} alt={evento.texto_alt_imagen ?? ""} loading="lazy" 
                    onError={() => setFotoRota(true)}/>
                )}
            </div>
            <div className="tarjeta-texto">
                <p className="etiquetas">
                    {evento.origen === "ayuntamiento" && <span className="oficial">Oficial</span>}
                    <span>{evento.categoria.nombre}</span>
                </p>
                <h2>{evento.titulo}</h2>
                <p className="fecha">
                    {formatoFecha.format(new Date(proxima.fecha_inicio))}
                    {otrasFechas > 0 && ` (+${otrasFechas} más)`}
                </p>
                <p>{evento.lugar.nombre}</p>
                {evento.precio !== null && <p>{formatoPrecio.format(evento.precio)}</p>}
            </div>
        </article>
    );
}

export default TarjetaEvento;