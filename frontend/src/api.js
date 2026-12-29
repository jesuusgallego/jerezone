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

// Manda datos a la API con un POST y devuelve su respuesta. Si algo
// falla lanza un error con un texto que se puede mostrar por pantalla
async function enviarDatos(ruta, datos){
    let respuesta;
    try{
        respuesta = await fetch(`${API_URL}${ruta}`, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(datos),
        });
    }catch{
        // Este error de fetch se produce si no ha podido hablar con la API
        throw new Error("No se ha podido conectar. Inténtalo de nuevo");
    }

    if(respuesta.ok){
        return respuesta.json();
    }

    // Estos errores los lanzamos nosotros, detail es una frase
    if(respuesta.status === 401 || respuesta.status === 409){
        const cuerpo = await respuesta.json();
        throw new Error(cuerpo.detail);
    }

    // El error 422 se produce porque algún campo no ha pasado la
    // validación de la API
    if(respuesta.status === 422){
        throw new Error("Revisa los datos del formulario");
    }

    throw new Error("Algo ha fallado. Inténtalo más tarde");
}

// Crea una cuenta nueva
export function registrar(datos){
    return enviarDatos("/auth/registro", datos);
}

// Comprueba el correo y la contraseña. Devuelve el token y la cuenta
export function iniciarSesion(datos){
    return enviarDatos("/auth/login", datos);
}