package com.nuisance.nuisance.antiabuso;

import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import com.nuisance.nuisance.dto.SolicitudReporte;

/**
 * HoneypotRegla
 */
@Component
@Order(1)
public class HoneypotRegla implements ReglaAntiAbuso{

    /** (non-Javadoc)
     * @see com.nuisance.nuisance.antiabuso.ReglaAntiAbuso#validar(com.nuisance.nuisance.dto.SolicitudReporte, java.lang.String)
     */
    @Override
public void validar(SolicitudReporte solicitud, String ipHash) {
    if (solicitud.getWebsite() != null && !solicitud.getWebsite().isBlank()) {
        throw new IllegalArgumentException("Solicitud inválida");
    }
}

@Override
public String codigoRechazo() {
    return "RECHAZADO_HONEYPOT";
    }
}