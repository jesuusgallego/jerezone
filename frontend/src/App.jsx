// Componente principal: cabecera común y la pantalla que toque según su URL
import { Routes, Route, Link, useLocation} from "react-router-dom";
import Agenda from "./pages/Agenda";
import DetalleEvento from "./pages/DetalleEvento";
import Login from "./pages/Login";

function App(){
    // pathname es la parte de la URL después del dominio, por ejemplo "/eventos/60"
    const { pathname } = useLocation();

    // Estamos en un detalle si la ruta empieza por /eventos/
    const enDetalle = pathname.startsWith("/eventos/");

    // Las pantallas de cuentas van de borde a borde
    const enCuenta = pathname === "/login";

    // Clase del main según la pantalla
    let claseMain = "";
    if (enDetalle) claseMain = "principal-detalle";
    if (enCuenta) claseMain = "principal-cuenta";

    return (
        <>  
            {/* En el detalle añadimos una segunda clase para poder ocular la
            cabcera en el móvil */}
            <header className={enDetalle ? "cabecera cabecera-detalle" : "cabecera"}>
                {/* Link es como un <a>, pero cambia de pantalla sin recargar toda la página*/}
                <h1>
                    <Link to="/"><img src="/jerezone-wordmark.svg" alt="JereZone" /></Link>
                </h1>
                <p>Qué hacer en Jerez</p>
            </header>

            {/* Repetimos la idea para el main, en el detalle la foto tiene que 
            llegar hasta los bordes, así que necesita quitarse el margen */}
            <main className={claseMain}>
                {/* Solo se pinta la Route cuya ruta coincide con la URL actual */}
                <Routes>
                    <Route path="/" element={<Agenda />} />
                    <Route path="/eventos/:id" element={<DetalleEvento />} />
                    <Route path="/login" element={<Login />} />
                </Routes>
            </main>
        </>
    );
}

export default App;