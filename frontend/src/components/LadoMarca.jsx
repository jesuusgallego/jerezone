// Animación a la izquierda en la página de bienvenida, 
// solo se ve en escritorio
import { Link } from "react-router-dom";
import bodega from "../assets/bodega.svg";
import logo from "../assets/jerezone-wordmark-oscuro.svg"
import "./LadoMarca.css";

function LadoMarca(){
    return(
        <section className="lado-marca">
            {/* La animación es un adorno, por eso el alt va vacío */}
            <img className="lado-marca-dibujo" src={bodega} alt="" />

            {/* El logo y la frase que están encima de la animación */}
            <div className="lado-marca-texto">
                <h1>
                    <Link to="/"><img src={logo} alt="JereZone" /></Link>
                </h1>
                <p>Todo lo que pasa en Jerez, en un solo sitio.</p>
            </div>
        </section>
    );
}

export default LadoMarca;