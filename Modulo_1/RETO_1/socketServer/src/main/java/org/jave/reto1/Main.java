package org.jave.reto1;

import java.io.IOException;
import java.net.ServerSocket;

public class Main {

    /**
     * Punto de entrada del programa. Inicia el servidor TCP en el puerto definido en Constants.SERVER_PORT.
     *
     */
    public static void main(String[] args) {
        try {
            Server server = new Server(new ServerSocket(Constants.SERVER_PORT));
            server.startServer();
        } catch (IOException e) {
            throw new RuntimeException(e);
        }
    }
}
