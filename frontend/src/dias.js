// Qué trozo del calendario cubre cada botón y qué eventos van dentro

// Los textos de los botones, en el orden en que salen
export const OPCIONES_DIA = ["Hoy", "Mañana", "Finde", "7 días"];

// Fecha opcional de la barra de direcciones, para probar con datos antiguos
// Se lee una sola vez al abrir la web, así no se pierde al cambiar de pantalla
export const DESDE = new URLSearchParams(window.location.search).get("desde");

// El momento actual, o el día que hayamos escrito en la barra
export function momentoActual(){
    return DESDE ? new Date(`${DESDE}T00:00`) : new Date();
}

// Una sesión sigue en pie si todavía no ha terminado en ese momento
// Si no hay fecha de fin usamos la de inicio
export function noHaTerminado(sesion, momento){
    return new Date(sesion.fecha_fin ?? sesion.fecha_inicio) >= momento;
}

// Devuelve el principio y el final del rango elegido
export function calcularRango(opcion, ahora){
    // Las 00:00 del dia n del intervalo
    // Si nos pasamos de mes o de año, Date lo ajusta solo
    function medianoche(n){
        return new Date(ahora.getFullYear(), ahora.getMonth(), ahora.getDate() + n);
    }

    // Desde ya hasta las 00:00 de mañana
    if (opcion === "Hoy"){
        return { inicio: ahora, fin: medianoche(1)};
    }

    // El día de mañana entero
    if (opcion === "Mañana"){
        return {inicio : medianoche(1), fin: medianoche(2)};
    }

    if (opcion === "Finde"){
        // getDay da 0 el domingo y 6 el sábado
        const diaSemana = ahora.getDay();
        // Días que faltan para el sábado. Si ya es domingo, fue ayer (-1)
        const hastaSabado = diaSemana === 0 ? -1 : 6 - diaSemana;
        // Si ya estamos en fin de semana, empieza ahora
        const inicio = hastaSabado > 0 ? medianoche(hastaSabado) : ahora;
        // Termina a las 00:00 del lunes, dos días después del sábado
        return { inicio, fin: medianoche(hastaSabado + 2)};
    }

    // 7 días: hoy y los seis siguientes
    return { inicio: ahora, fin: medianoche(7)};
}

// Se queda con los eventos que tienen alguna sesión dentro del rango
export function filtrarPorRango(eventos, {inicio, fin}){
    return eventos
    // Copia de cada evento, pero solo con las sesiones del rango
    .map((evento) => ({
        ...evento,
        // Una sesión entra si empieza antes de que acabe el rango
        // y termina después de que empiece
        sesiones: evento.sesiones.filter((s) =>
        new Date(s.fecha_inicio) < fin && noHaTerminado(s, inicio)),
    }))
    // Fuera se quedan los eventos que no tienen sesiones
    .filter((evento) => evento.sesiones.length > 0)
    // Primero lo que empieza antes
    .sort((a, b) =>
        new Date(a.sesiones[0].fecha_inicio) - new Date(b.sesiones[0].fecha_inicio));
}