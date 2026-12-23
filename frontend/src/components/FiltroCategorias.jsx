// Fila de botones para filtrar la agenda por categoria
import "./FiltroCategorias.css"

function FiltroCategorias({ categorias, seleccionada, alCambiar }){
    return (
        <nav className="filtros" aria-label="Filtrar por categoría">
            {/* null significa "sin filtro", es decir, se ven todos los eventos*/}
            <button aria-pressed={seleccionada === null} onClick={() => alCambiar(null)}>
                Todas
            </button>

            {categorias.map((nombre) => (
                // El nombre no se repite por lo que hace de key
                <button
                    key={nombre}
                    aria-pressed={seleccionada === nombre}
                    onClick={() => alCambiar(nombre)}
                >
                    {nombre}
                </button>
            ))}
        </nav>
    );
}

export default FiltroCategorias;