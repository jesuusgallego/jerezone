// Línea de encima de las filas que dice qué dias estamos viendo
import { Clock } from "lucide-react";
import "./LineaFecha.css";

// momento es el texto azul y fecha es el gris
function LineaFecha({momento, fecha}){
    return(
        <p className="linea-fecha">
            <span className="linea-momento">
                {/* El reloj es decorativo, el texto ya lo explica */}
                <Clock size={14} strokeWidth={2.5} aria-hidden="true" />
                {momento}
            </span>
            <span className="linea-dia">{fecha}</span>
        </p>
    );
}

export default LineaFecha;