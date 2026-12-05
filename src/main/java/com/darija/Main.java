package com.darija;

import org.glassfish.grizzly.http.server.HttpServer;
import org.glassfish.jersey.grizzly2.httpserver.GrizzlyHttpServerFactory;
import org.glassfish.jersey.server.ResourceConfig;

import java.net.URI;

public class Main {
    public static final String BASE_URI = "http://localhost:8080/api/";

    public static void main(String[] args) throws Exception {
        ResourceConfig config = new ResourceConfig().packages("com.darija");
        config.property("jersey.config.server.wadl.disableWadl", "true");
        if (System.getenv("API_USER") == null || System.getenv("API_PASSWORD") == null
                || System.getenv("GEMINI_API_KEY") == null) {
            System.err.println("Set API_USER, API_PASSWORD and GEMINI_API_KEY environment variables.");
            System.exit(1);
        }
        HttpServer server = GrizzlyHttpServerFactory.createHttpServer(URI.create(BASE_URI), config);
        Runtime.getRuntime().addShutdownHook(new Thread(server::shutdownNow));
        System.out.println("Server running at " + BASE_URI + "translate");
        Thread.currentThread().join();
    }
}