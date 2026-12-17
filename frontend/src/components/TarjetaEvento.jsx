// Pinta un evento de la agenda, tal cual lo manda la API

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
    const otrasFecha = evento.sesiones.length -1;

    return (
        <article>
            {/* Solo hay imagen si el evento la trae*/}
            {evento.url_imagen && (
                <img src={evento.url_imagen} alt={evento.texto_alt_imagen ?? ""} width="240" loading="lazy" />
            )}
            <p>
                {evento.categoria.nombre}
                {evento.origen === "ayuntamiento" && " · Oficial"}
            </p>
            <p>{evento.lugar.nombre}</p>
            {/* Si no sabemos el precio no ponemos nada*/}
            {evento.precio !== null && <p>{formatoPrecio.format(evento.precio)}</p>}  
        </article>
    );
}

export default TarjetaEvento;