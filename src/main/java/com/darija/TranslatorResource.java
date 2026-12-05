package com.darija;

import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.POST;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;

import java.util.Map;

@Path("translate")
public class TranslatorResource {

    private static final GeminiClient GEMINI = new GeminiClient();
    private static final int MAX_CHARS = 2000;

    @GET
    @Produces(MediaType.TEXT_PLAIN)
    public String ping() {
        return "ok";
    }

    @POST
    @Consumes(MediaType.APPLICATION_JSON)
    @Produces(MediaType.APPLICATION_JSON)
    public Response translate(TranslationRequest req) {
        if (req == null || req.text() == null || req.text().isBlank())
            return error(Response.Status.BAD_REQUEST, "text is required");
        if (req.text().length() > MAX_CHARS)
            return error(Response.Status.BAD_REQUEST, "text too long (max " + MAX_CHARS + " chars)");
        try {
            String translation = GEMINI.translate(req.text());
            return Response.ok(new TranslationResponse(translation)).build();
        } catch (Exception e) {
            e.printStackTrace();
            return error(Response.Status.BAD_GATEWAY, "translation service unavailable");
        }
    }

    private Response error(Response.Status status, String message) {
        return Response.status(status).entity(Map.of("error", message)).build();
    }
}