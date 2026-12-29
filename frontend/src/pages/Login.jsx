// Pantalla de inicio de sesión
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import LadoMarca from "../components/LadoMarca";
import { iniciarSesion } from "../api";
import "./Cuenta.css";

function Login(){
    // Mensaje de error y si estamos esperando a la API
    const [error, setError] = useState("");
    const [enviando, setEnviando] = useState(false);

    // Sirve para cambiar de pantalla desde el código
    const navigate = useNavigate();

    async function enviar(evento){
        evento.preventDefault();

        // Junta los campos en un objeto, usando el "name" de cada uno
        const datos = Object.fromEntries(new FormData(evento.currentTarget));

        setError("");
        setEnviando(true);
        try{
            // El token que devuelve se guardará en el paso 6
            await iniciarSesion(datos);
            navigate("/");
        }catch(fallo){
            setError(fallo.message);
            setEnviando(false);
        }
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

                    {/* role="alert" hace que se pueda ver por pantalla */}
                    {error && <p className="cuenta-error" role="alert">{error}</p>}

                    {/* Desactivado mientras se está enviando los datos del formulario */}
                    <button type="submit" className="boton-principal" disabled={enviando}>
                        {enviando ? "Entrando..." : "Entrar"}
                    </button>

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