package com.darija;

import jakarta.annotation.Priority;
import jakarta.ws.rs.Priorities;
import jakarta.ws.rs.container.ContainerRequestContext;
import jakarta.ws.rs.container.ContainerRequestFilter;
import jakarta.ws.rs.core.HttpHeaders;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.core.SecurityContext;
import jakarta.ws.rs.ext.Provider;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.Principal;
import java.util.Base64;
import java.util.Map;

@Provider
@Priority(Priorities.AUTHENTICATION)
public class BasicAuthFilter implements ContainerRequestFilter {

    private static final String REALM = "Darija Translator";
    private final String validUser = System.getenv("API_USER");
    private final String validPass = System.getenv("API_PASSWORD");

    @Override
    public void filter(ContainerRequestContext ctx) {
        String header = ctx.getHeaderString(HttpHeaders.AUTHORIZATION);
        if (header == null || !header.regionMatches(true, 0, "Basic ", 0, 6)) {
            deny(ctx);
            return;
        }

        String decoded;
        try {
            decoded = new String(Base64.getDecoder().decode(header.substring(6).trim()),
                    StandardCharsets.UTF_8);
        } catch (IllegalArgumentException e) {
            deny(ctx);
            return;
        }

        int colon = decoded.indexOf(':');
        if (colon < 0) {
            deny(ctx);
            return;
        }
        String user = decoded.substring(0, colon);
        String pass = decoded.substring(colon + 1);

        boolean userOk = safeEquals(user, validUser);
        boolean passOk = safeEquals(pass, validPass);
        if (!(userOk && passOk)) {
            deny(ctx);
            return;
        }

        ctx.setSecurityContext(new SecurityContext() {
            @Override public Principal getUserPrincipal() { return () -> user; }
            @Override public boolean isUserInRole(String role) { return "user".equals(role); }
            @Override public boolean isSecure() { return ctx.getSecurityContext().isSecure(); }
            @Override public String getAuthenticationScheme() { return BASIC_AUTH; }
        });
    }

    private static boolean safeEquals(String a, String b) {
        return MessageDigest.isEqual(a.getBytes(StandardCharsets.UTF_8),
                b.getBytes(StandardCharsets.UTF_8));
    }

    private static void deny(ContainerRequestContext ctx) {
        ctx.abortWith(Response.status(Response.Status.UNAUTHORIZED)
                .header(HttpHeaders.WWW_AUTHENTICATE, "Basic realm=\"" + REALM + "\", charset=\"UTF-8\"")
                .type(MediaType.APPLICATION_JSON)
                .entity(Map.of("error", "authentication required"))
                .build());
    }
}