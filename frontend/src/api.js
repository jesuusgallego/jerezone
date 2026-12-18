// Aquí van las llamadas a la API, así los componentes solo se preocupan de pintar

// En Netlify se usa la variable de entorno y en mi ordenador la API local
const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000"

// Pide los eventos de la agenda. "desde" es opcional
export async function obtenerEventos(desde){
    // Solo añadimos el filtro si nos han pasado una fecha
    const filtro = desde ? `?desde=${encodeURIComponent(desde)}` : "";
    const respuesta = await fetch(`${API_URL}/eventos${filtro}`);

    // fetch no da error con un 404 o un 500, hay que comprobarlo a mano
    if (!respuesta.ok){
        throw new Error(`La API ha respondido con un error ${respuesta.status}`);
    }

    return respuesta.json();
}

// Pide un solo evento con todos sus datos
// Devuelve null si el evento no existe
export async function obtenerEvento(id){
    const respuesta = await fetch(`${API_URL}/eventos/${id}`);

    // Fallo 404 para dejar claro que el evento no existe y no falla el servidor
    // Devolvemos null para que se muestre por pantalla "Evento no encontrado"
    if (respuesta.status === 404){
        return null;
    }

    // Cualquier otro error, se trata como tal
    if (!respuesta.ok){
        throw new Error(`La API ha respondido con un error ${respuesta.status}`);
    }

    return respuesta.json();
}