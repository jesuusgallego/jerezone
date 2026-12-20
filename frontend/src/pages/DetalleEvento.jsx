// Pantalla con los detalles de un evento
import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { obtenerEvento } from "../api";
import { formatoFechaLarga, formatoPrecio } from "../formato";

function DetalleEvento(){
    // useParams lee el id de la URL, que llega como texto

    const { id } = useParams();

    // Hay tres estados posibles, por eso undefined y null:
    // undefined = la API todavía no ha contestado
    // null = el evento no existe
    // objeto = el evento
    const [evento, setEvento] = useState(undefined);
    const [error, setError] = useState("");

    // Si la foto no carga se quita, igual que ocurre con la tarjeta
    const [ fotoRota, setFotoRota] = useState(false);

    // Pedimos el evento al cargar la pantalla
    useEffect(() => {
        obtenerEvento(id)
        .then(setEvento)
        .catch(() => setError("No se ha podido cargar el evento"));
    }, [id]);

    // Los return anticipados van después de los hooks, ya que React
    // exige que los hooks se llamen siempre en el mismo orden
    if (error) return <p>{error}</p>
    if (evento === undefined) return <p>Cargando evento...</p>;
    if (evento === null){
        return (
            <>
                <p>Evento no encontrado</p>
                <Link to="/">Volver a la agenda</Link>
            </>
        );
    }

    return (
        <article className="detalle">
            <Link to="/" className="volver">Volver a la agenda</Link>
            <div className="detalle-foto">
            {evento.url_imagen && !fotoRota && (
                <img src={evento.url_imagen} alt={evento.texto_alt_imagen ?? ""}
                onError={() => setFotoRota(true)} />
            )}
            </div>

            <p className="etiquetas">
                {evento.origen === "ayuntamiento" && <span className="oficial">Oficial</span>}
                <span>{evento.categoria.nombre}</span>
            </p>

            <h2>{evento.titulo}</h2>
            {evento.subtitulo && <p className="subtitulo">{evento.subtitulo}</p>}

            <p>
                <strong>{evento.lugar.nombre}</strong>
                {evento.lugar.direccion && <><br />{evento.lugar.direccion}</>}
            </p>
            {evento.precio !== null && <p>{formatoPrecio.format(evento.precio)}</p>}

            <h3>Fechas</h3>
            <ul className="sesiones">
                {evento.sesiones.map((sesion) => (
                    <li key={sesion.id}>
                        {formatoFechaLarga.format(new Date(sesion.fecha_inicio))}
                        {sesion.cancelado && <span className="cancelado">Cancelado</span>}
                        {sesion.url_origen && (
                            <a href={sesion.url_origen} target="_blank" rel="noopener noreferrer">
                                Más información
                            </a>
                        )}
                    </li>
                ))}
            </ul>

            {/* La descripción llega en HTML, así que no se puede poner como texto normal*/}
            {evento.descripcion && (
                <div className="descripcion"
                dangerouslySetInnerHTML={{ __html: evento.descripcion }} />
            )}
        </article>
        
    );
}

export default DetalleEvento;