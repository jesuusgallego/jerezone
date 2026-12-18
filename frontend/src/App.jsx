// Componente principal: cabecera común y la pantalla que toque según su URL
import { Routes, Route, Link} from "react-router-dom";
import Agenda from "./pages/Agenda";
import DetalleEvento from "./pages/DetalleEvento";

function App(){
    return (
        <>
            <header className="cabecera">
                {/* Link es como un <a>, pero cambia de pantalla sin recargar toda la página*/}
                <h1>
                    <Link to="/"><img src="/jerezone-wordmark.svg" alt="JereZone" /></Link>
                </h1>
                <p>Qué hacer en Jerez</p>
            </header>
            <main>
                {/* Solo se pinta la Route cuya ruta coincide con la URL actual */}
                <Routes>
                    <Route path="/" element={<Agenda />} />
                    <Route path="/eventos/:id" element={<DetalleEvento />} />
                </Routes>
            </main>
        </>
    );
}

export default App;