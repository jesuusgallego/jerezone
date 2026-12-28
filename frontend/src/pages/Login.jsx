// Pantalla de inicio de sesión
import { Link } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import LadoMarca from "../components/LadoMarca";
import "./Cuenta.css";

function Login(){
    // La llamada a la API va más adelante
    function enviar(evento){
        evento.preventDefault();
    }

    return (
        <div className="cuenta-mitades">
            <LadoMarca />

            <div className="cuenta">
                <div className="cuenta-cabecera">
                    {/* El icono no tiene texto */}
                    <Link to="/" className="cuenta-volver" aria-label="Volver a la agenda">
                        <ArrowLeft size={20} strokeWidth={2.5} />
                    </Link>
                    <div>
                        <h2>Iniciar sesión</h2>
                        <p>Entra para guardar eventos o publicar los tuyos.</p>
                    </div>
                </div>

                <form onSubmit={enviar}>
                    {/* Al meter el input dentro del label se quedan
                    unidos: si pulsas el texto, el cursor va al campo */}
                    <label className="campo">
                        <span>Correo electrónico</span>
                        <input type="email" name="email" autoComplete="email" required />
                    </label>
                    <label className="campo">
                        <span>Contraseña</span>
                        <input type="password" name="contrasena"
                            autoComplete="current-password" required />
                    </label>

                    <button type="submit" className="boton-principal">Entrar</button>

                    <p className="cuenta-cambio">
                        ¿No tienes cuenta? <Link to="/registro">Regístrate</Link>
                    </p>
                    <p className="cuenta-nota">Para ver la agenda no hace falta cuenta.</p>
                </form>
            </div>

        </div>
    );
}

export default Login;