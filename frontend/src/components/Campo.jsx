// Un campo de formulario: el nombre, la caja y, si falla, el aviso
import "./Campo.css";

// "...atributos" contiene el resto de propiedades
// para pasárselas al input
function Campo({ etiqueta, error, ...atributos}){
    return(
        // Al meter el input dentro del label se quedan unidos,
        // si pulsas el texto, el cursor va al campo
        <label className="campo">
            <span>{etiqueta}</span>
            {error && <small className="campo-error">{error}</small>}
            <input {...atributos} aria-invalid={Boolean(error)} />
        </label>
    );
}

export default Campo;