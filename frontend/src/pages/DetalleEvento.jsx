// Pantalla de detalles de un evento provisional
import { useParams } from "react-router-dom";

function DetalleEvento(){
    // useParams lee la parte variable de la URL, siempre llega como texto

    const { id } = useParams();

    return <p>Detalle del evento {id}</p> 
}

export default DetalleEvento;