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

// Fecha larga para el detalle de cada evento
export const formatoFechaLarga = new Intl.DateTimeFormat("es-ES", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "Europe/Madrid",
});

// Precio en euros con uso de coma en vez de punto
export const formatoPrecio = new Intl.NumberFormat("es-ES", {
    style: "currency",
    currency: "EUR",
});