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

// Formatos de la línea que dice qué días se están viendo. No llevan
// zona horaria porque el rango también se calcula con la hora del dispositivo
const horaLocal = new Intl.DateTimeFormat("es-ES", {hour: "2-digit", minute: "2-digit"});
const semanaLocal = new Intl.DateTimeFormat("es-ES", {weekday: "long"});
const diaMesLocal = new Intl.DateTimeFormat("es-ES", {day: "numeric", month: "short"});

// Por ejemplo "viernes 25 abr"
function conDiasSemana(fecha){
    return `${semanaLocal.format(fecha)} ${diaMesLocal.format(fecha)}`;
}

// Por ejemplo "26 y 27 abr" o, si cambia el mes, "31 may y 1 jun"
function dosFechas(primera, union, ultima){
    // Dentro del mismo mes, el mes se escribe una sola vez
    const mismoMes = primera.getMonth() === ultima.getMonth();
    const comienzo = mismoMes ? primera.getDate() : diaMesLocal.format(primera);
    return `${comienzo} ${union} ${diaMesLocal.format(ultima)}`;
}

// Textos que explican el rango elegido: desde cuándo y qué fecha es
export function describirRango(opcion, {inicio, fin}){
    // fin son 00:00 del día de después, así que el último es el anterior
    const ultimo = new Date(fin.getFullYear(), fin.getMonth(), fin.getDate() - 1);

    if(opcion === "Hoy"){
        return {momento: `Desde ahora · ${horaLocal.format(inicio)}`, fecha: conDiasSemana(inicio)};
    }

    if (opcion === "Mañana"){
        return {momento: "Desde las 00:00", fecha: conDiasSemana(inicio)};
    }

    if (opcion === "Finde"){
        // El sábado es el día antes del último, aunque hoy ya sea domingo
        const sabado = new Date(ultimo.getFullYear(), ultimo.getMonth(), ultimo.getDate() - 1);
        return {momento: "Sábado y domingo", fecha: dosFechas(sabado, "y", ultimo)};
    }

    return { momento: "Próximos 7 días", fecha: dosFechas(inicio, "al", ultimo)};
}