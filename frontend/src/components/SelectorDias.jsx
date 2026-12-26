// Botones para elegir de qué días queremos ver eventos
import { OPCIONES_DIA } from "../dias";
import "./SelectorDias.css"

// seleccionado es el día marcado y alCambiar la función que avisa a la agenda
function SelectorDias({seleccionado, alCambiar}){
    return (
        <nav className="dias" aria-label="Filtrar por día">
            {/* Un botón por cada opción, el texto no se repite
            y sirve de key */}
            {OPCIONES_DIA.map((opcion) => (
                <button
                    key={opcion}
                    aria-pressed={seleccionado === opcion}
                    onClick={() => alCambiar(opcion)}
                >
                    {opcion}
                </button>
            ))}
        </nav>
    );
}

export default SelectorDias;