// Pantalla para crear una cuenta, tanto de usuario como de organizador
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import { registrar } from "../api";
import LadoMarca from "../components/LadoMarca";
import "./Cuenta.css";

function Registro(){
    // El tipo de cuenta que se va a crear.
    const [esOrganizador, setEsOrganizador] = useState(true);

    // Mensaje de error y si estamos esperando a la API
    const[error, setError] = useState("");
    const[enviando, setEnviando] = useState(false);

    // Sirve para cambiar de pantalla desde el código
    const navigate = useNavigate();

    async function enviar(evento){
        evento.preventDefault();

        // Junta los campos en un objeto, usando el "name" de cada uno
        const datos = Object.fromEntries(new FormData(evento.currentTarget));
        // El rol no es un campo, sale del botón elegido arriba
        datos.rol = esOrganizador ? "organizador" : "usuario";

        setError("");
        setEnviando(true);
        try{
            await registrar(datos);
            navigate("/");
        }catch (fallo){
            setError(fallo.message);
            setEnviando(false);
        }
    }

    return (
        <div className="cuenta-mitades">
            <LadoMarca />

            <div className="cuenta cuenta-registro">
                <div className="cuenta-cabecera">
                    {/* El icono no tiene texto */}
                    <Link to="/" className="cuenta-volver" aria-label="Volver a la agenda">
                        <ArrowLeft size={20} strokeWidth={2.5} />
                    </Link>
                    <h2>Crear cuenta</h2>

                    {/* aria-pressed dice cuál está elegido */}
                    <div className="opciones">
                        <button type="button" className="opcion"
                            aria-pressed={!esOrganizador}
                            onClick={() => setEsOrganizador(false)}>
                            <strong>Ver eventos</strong>
                            Guardar y seguir
                        </button>
                        <button type="button" className="opcion"
                            aria-pressed={esOrganizador}
                            onClick={() => setEsOrganizador(true)}>
                            <strong>Publicar eventos</strong>
                            Soy local, peña o grupo
                        </button>
                    </div>
                </div>

                {/* Cada name es igual que el campo que espera la API */}
                <form onSubmit={enviar}>
                    <label className="campo">
                        <span>{esOrganizador ? "Nombre del local o grupo" : "Nombre"}</span>
                        <input type="text" name="nombre" maxLength={100} required
                            autoComplete={esOrganizador ? "organization" : "name"} />
                    </label>

                    {/* El tipo solo lo tienen los organizadores */}
                    {esOrganizador && (
                        <label className="campo">
                            <span>Tipo</span>
                            <input type="text" name="tipo_organizador" maxLength={50}
                                placeholder="Tabanco, peña, bodega..." required />
                        </label>
                    )}

                    <label className="campo">
                        <span>Correo electrónico</span>
                        <input type="email" name="email" autoComplete="email" required />
                    </label>
                    <label className="campo">
                        <span>Contraseña</span>
                        {/* new-password hace que el navegador proponga una nueva */}
                        <input type="password" name="contrasena" autoComplete="new-password"
                            minLength={8} maxLength={128}
                            placeholder="Mínimo 8 caracteres" required />
                    </label>

                    {/* Si hay un error, este aviso deja su sitio */}
                    {esOrganizador && !error && (
                        <p className="cuenta-aviso">Podrás publicar en cuanto crees la cuenta.</p>
                    )}

                    {error && <p className="cuenta-error" role="alert">{error}</p>}

                    <button type="submit" className="boton-principal" disabled={enviando}>
                        {enviando
                            ? "Creando cuenta..."
                            : esOrganizador ? "Crear cuenta de organizador" : "Crear cuenta"}
                    </button>

                    <p className="cuenta-cambio">
                        ¿Ya tienes cuenta? <Link to="/login">Inicia sesión</Link>
                    </p>
                </form>
            </div>
        </div>
    );
}

export default Registro;