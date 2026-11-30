package com.nuisance.nuisance.antiabuso;

import jakarta.servlet.http.HttpServletRequest;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;

@Component
public class IpHasher {

    private final SecretKeySpec llave;

    public IpHasher(@Value("${app.ip-hash-secret}") String secreto) {
        this.llave = new SecretKeySpec(
            secreto.getBytes(StandardCharsets.UTF_8), "HmacSHA256"
        );
    }

    public String hash(HttpServletRequest request) {
        // Tomcat ya resuelve la IP real gracias a forward-headers-strategy
        String ip = request.getRemoteAddr();
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(llave);
            byte[] hashBytes = mac.doFinal(ip.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder();
            for (byte b : hashBytes) {
                hex.append(String.format("%02x", b));
            }
            return hex.toString();
        } catch (Exception e) {
            throw new RuntimeException("Error al anonimizar la IP", e);
        }
    }
}   