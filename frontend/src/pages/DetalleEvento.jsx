// Pantalla con los detalles de un evento
import { useEffect, useState, useRef } from "react";
import { useParams, Link } from "react-router-dom";
import { obtenerEvento } from "../api";
import { fechaConHora, formatoHora, formatoPrecio, formatoDiaSemana, formatoDiaMes } from "../formato";
import { ArrowLeft, Calendar, Euro, ExternalLink, MapPin, Repeat, Tag, X } from "lucide-react";
import { momentoActual, noHaTerminado } from "../dias";
import "./DetalleEvento.css"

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

    // Referencia al visor del cartel, para poder abrirlo y cerrarlo
    const visor = useRef(null);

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

    // Sesiones que todavía no han terminado
    const ahora = momentoActual();
    const pendientes = evento.sesiones.filter((s) => noHaTerminado(s, ahora));

    // Si no queda ninguna, el evento ya pasó y enseñamos las que tuvo
    const mostradas = pendientes.length > 0 ? pendientes : evento.sesiones;

    // Las que no están canceladas. Si lo están todas, el evento está cancelado
    const activas = mostradas.filter((s) => !s.cancelado);
    const validas = activas.length > 0 ? activas : mostradas;

    // Las sesiones vienen ordenadas, así que la primera es la más cercana
    const proxima = validas[0];

    // Si hay más de una sesión, el evento se repite
    const seRepite = mostradas.length > 1;

    // Aviso de arriba, vacío si todo va con normalidad
    let aviso = "";
    if (pendientes.length === 0) aviso = "Este evento ya ha concluido";
    if (activas.length === 0) aviso = "Evento cancelado";

    // Textos del recuadro negro
    const ultima = validas[validas.length - 1];
    const primerDia = formatoDiaMes.format(new Date(proxima.fecha_inicio));
    const ultimoDia = formatoDiaMes.format(new Date(ultima.fecha_inicio));
    const hora = formatoHora.format(new Date(proxima.fecha_inicio));

    // Hacemos comparación para saber si todas las sesiones son el mismo día
    const mismoDia = primerDia === ultimoDia;

    // Comparamos si empiezan todas las sesiones a la misma hora
    const mismaHora = validas.every(
        (sesion) => formatoHora.format(new Date(sesion.fecha_inicio)) === hora
    );

    // Enlace a la web de origen
    const urlOrigen = evento.sesiones.find((s) => s.url_origen)?.url_origen;

    // El precio puede llegar como texto, lo pasamos a valor numérico
    const gratis = evento.precio !== null && Number(evento.precio) === 0;

    return (
        <article className="detalle">
            <div className="detalle-foto">
                {evento.url_imagen && !fotoRota && (
                    // La foto va dentro de un botón
                    <button type="button" className="ver-cartel" aria-label="Ver el cartel completo"
                    onClick={() => visor.current.showModal()}>
                        <img src={evento.url_imagen} alt={evento.texto_alt_imagen ?? ""}
                        onError={() => setFotoRota(true)} />
                    </button>
                )}
                {/* Botón de volver a la agenda haciendo uso de link */}
                <Link to="/" className="volver" aria-label="Volver a la agenda">
                    <ArrowLeft size={20} strokeWidth={2.5} />
                </Link>
            </div>

            <div className="detalle-cuerpo">
                {evento.origen === "ayuntamiento" && (
                    <span className="oficial">Oficial · Ayuntamiento de Jerez</span>
                )}

                <h2>{evento.titulo}</h2>
                {evento.subtitulo && <p className="subtitulo">{evento.subtitulo}</p>}

                {aviso && <p className="aviso">{aviso}</p>}

                {/* Con varias fechas se ve el recuadro negro, con una sola
                se muestar una fila */}
                {seRepite ? (
                    <>
                        <div className="repeticion">
                            <Repeat size={24} strokeWidth={2.2} />
                            <div>
                                <strong>
                                    {validas.length}{" "}
                                    {mismoDia
                                        ? (validas.length === 1 ? "pase" : "pases")
                                        : (validas.length === 1 ? "fecha" : "fechas")}
                                </strong>
                                <span>
                                    {mismoDia ? primerDia : `Del ${primerDia} al ${ultimoDia}`}
                                    {mismaHora && ` · ${hora}`}
                                </span>
                            </div>
                        </div>

                        <p className="etiqueta-fechas">
                            {pendientes.length > 0 ? "Próximas fechas" : "Fechas"}
                        </p>
                        <ul className="fechas">
                            {mostradas.map((sesion) => {
                                const fecha = new Date(sesion.fecha_inicio);
                                return (
                                    <li key={sesion.id} className={sesion.id === proxima.id ? "fecha-chip activa": "fecha-chip"}>
                                        <span className="dia-semana">{formatoDiaSemana.format(fecha)}</span>
                                        <span className="dia-mes">{formatoDiaMes.format(fecha)}</span>
                                        {/* La hora solo sale si no es la misma en todas */}
                                        {!mismaHora && <span className="hora-chip">{formatoHora.format(fecha)}</span>}
                                        {sesion.cancelado && <span className="cancelado">Cancelado</span>}
                                    </li>
                                );
                            })}
                        </ul> 
                    </>
                ) : (
                    <div className="fila">
                        <span className="icono"><Calendar size={18} /></span>
                        <div>
                            <strong>{fechaConHora(proxima.fecha_inicio)}</strong>
                            {proxima.fecha_fin && (
                                <span className="secundario">
                                    Termina a las {formatoHora.format(new Date(proxima.fecha_fin))}
                                </span>
                            )}
                        </div>
                    </div>
                )}

                <div className="fila">
                    <span className="icono"><MapPin size={18} /></span>
                    <div>
                        <strong>{evento.lugar.nombre}</strong>
                        {evento.lugar.direccion && (
                            <span className="secundario">{evento.lugar.direccion}</span>
                        )}
                    </div>
                </div>

                {/* Si no hay precio la fila no sale */}
                {evento.precio !== null && (
                    <div className="fila">
                        <span className="icono"><Euro size={18} /></span>
                        <strong>{gratis ? "Entrada libre": formatoPrecio.format(evento.precio)}</strong>
                    </div>
                )}

                <div className="fila">
                    <span className="icono"><Tag size={18} /></span>
                    <strong>{evento.categoria.nombre}</strong>
                </div>

                {/* La descripción llega en HTML ya limpiado gracias a nh3 */}
                {evento.descripcion && (
                    <>
                        <h3>Descripción</h3>
                        <div className="descripcion"
                        dangerouslySetInnerHTML={{ __html: evento.descripcion }} />
                    </>
                )}

                {urlOrigen && (
                    <a className="boton-enlace" href={urlOrigen} target="_blank" rel="noopener noreferrer">
                        Ver en jerez.es <ExternalLink size={16} strokeWidth={2.5} />
                    </a>
                )}
            </div>

            {/* Visor con el cartel entero. Se cierra al pulsar en cualquier sitio */}
            {evento.url_imagen && !fotoRota && (
                <dialog ref={visor} className="visor" onClick={() => visor.current.close()}>
                    <img src={evento.url_imagen} alt={evento.texto_alt_imagen ?? ""} />
                    <button type="button" className="cerrar" aria-label="Cerrar">
                        <X size={20} strokeWidth={2.5} />
                    </button>
                </dialog>
            )}
        </article>
        
    );
}

export default DetalleEvento;