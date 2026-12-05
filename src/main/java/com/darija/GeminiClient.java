
package com.darija;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

public class GeminiClient {

    private static final String MODEL = "gemini-3.5-flash-lite";

    private static final String URL =
            "https://generativelanguage.googleapis.com/v1beta/models/"
                    + MODEL + ":generateContent";

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(30))
            .build();

    private final ObjectMapper mapper = new ObjectMapper();

    private final String apiKey = System.getenv("GEMINI_API_KEY");

    public String translate(String text) throws Exception {

        if (apiKey == null || apiKey.isBlank()) {
            throw new IllegalStateException("GEMINI_API_KEY not set");
        }

        String prompt = "Translate the following text to Moroccan Arabic (Darija), "
                + "written in Arabic script. Return only the translation, nothing else.\n\n"
                + text;

        ObjectNode body = mapper.createObjectNode();

        body.putArray("contents")
                .addObject()
                .putArray("parts")
                .addObject()
                .put("text", prompt);

        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(URL))
                .header("Content-Type", "application/json")
                .header("x-goog-api-key", apiKey)
                .timeout(Duration.ofSeconds(60))
                .POST(HttpRequest.BodyPublishers.ofString(
                        mapper.writeValueAsString(body)))
                .build();

        HttpResponse<String> response = client.send(
                request,
                HttpResponse.BodyHandlers.ofString()
        );

        if (response.statusCode() != 200) {
            throw new RuntimeException(
                    "Gemini error " + response.statusCode()
                            + ": " + response.body()
            );
        }

        JsonNode root = mapper.readTree(response.body());

        JsonNode translation =
                root.at("/candidates/0/content/parts/0/text");

        if (translation.isMissingNode()) {
            throw new RuntimeException(
                    "No translation found. Response: " + response.body()
            );
        }

        return translation.asText().trim();
    }

    public static void main(String[] args) throws Exception {
        GeminiClient gemini = new GeminiClient();

        System.out.println(
                gemini.translate("Hello, how are you today?")
        );
    }
}
