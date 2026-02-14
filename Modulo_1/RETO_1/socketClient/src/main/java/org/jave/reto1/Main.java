package org.jave.reto1;

import java.io.IOException;

public class Main {

    /**
     * Punto de entrada del programa. Crea una instancia del cliente, inicia la interacción con el servidor y luego cierra la sesión.
     * Si ocurre una excepción de E/S durante la ejecución, se lanza una RuntimeException para manejar el error de manera adecuada.
     *
     * @param args
     */
    public static void main(String[] args) {
        try {
            Client client = new Client();
            client.interactWithServer();
            client.endSession();
        } catch (IOException e) {
            throw new RuntimeException(e);
        }
    }
}
