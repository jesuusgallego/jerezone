// Revisa los formularios antes de mandarlos a la API
import { useState } from "react";

// Formato correto de correo electrónico
const FORMA_CORREO = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

// Devuelve lo que le pasa a un campo, o "" si está bien
function revisarCampo(campo){
    // En la contraseña los espacios cuentan, el resto no
    const valor = campo.type === "password" ? campo.value : campo.value.trim();

    if (campo.required && valor === "") return "Obligatorio";
    if (campo.type === "email" && !FORMA_CORREO.test(valor)) return "Correo no válido";
    if (campo.minLenght > 0 && valor.length < campo.minLenght){
        return `Mínimo ${campo.minLenght} caracteres`;
    }
    return "";
}

export function useValidacion(){
    // Guarda el aviso de cada campo
    const [errores, setErrores] = useState({});

    // Devuelve true si está todo bien
    function revisar(formulario){
        const fallos = {};
        for (const campo of formulario.querySelectorAll("input")){
            const mensaje = revisarCampo(campo);
            if (mensaje) fallos[campo.name] = mensaje;
        }
        setErrores(fallos);

        // El cursor salta al primer campo que falla
        const primero = Object.keys(fallos)[0];
        if (primero) formulario.elements[primero].focus();
        return !primero;
    }

    // Al escribir en un campo se quita el aviso
    function corregir(evento){
        const { name } = evento.target;
        setErrores((anteriores) => ({ ...anteriores, [name]: ""}));
    }

    // Quita todos los avisos
    function limpiar(){
        setErrores({});
    }

    return { errores, revisar, corregir, limpiar};
}