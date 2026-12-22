// Formatos de fecha y precio que se usan en varias pantallas
// Con esto conseguimos no tener que estar reutilizando código

//Fecha corta para las tarjetas de la agenda
export const formatoFecha = new Intl.DateTimeFormat("es-ES", {
    weekday: "short",
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "Europe/Madrid",
});

// Solo el día, para el detalle
const formatoDia = new Intl.DateTimeFormat("es-ES", {
    weekday: "long",
    day: "numeric",
    month: "short",
    timeZone: "Europe/Madrid",
});

// Solo la hora
export const formatoHora = new Intl.DateTimeFormat("es-ES", {
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "Europe/Madrid",
});

// Día de la semana abreviado, para los recuadros de las fechas
export const formatoDiaSemana = new Intl.DateTimeFormat("es-ES", {
    weekday: "short",
    timeZone: "Europe/Madrid",
});

// Día y mes cortos, para la segunda línea de los recuadros
export const formatoDiaMes = new Intl.DateTimeFormat("es-ES", {
    day: "numeric",
    month: "short",
    timeZone: "Europe/Madrid",
});

// Dia y hora juntos
export function fechaConHora(fechaIso){
    const fecha = new Date(fechaIso);
    return `${formatoDia.format(fecha)} · ${formatoHora.format(fecha)}`
}

// Precio en euros con uso de coma en vez de punto
export const formatoPrecio = new Intl.NumberFormat("es-ES", {
    style: "currency",
    currency: "EUR",
});