package com.nuisance.nuisance.antiabuso;

import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import com.nuisance.nuisance.dto.SolicitudReporte;
import com.nuisance.nuisance.repository.IntentoEnvioRepository;
import com.nuisance.nuisance.exception.ReglaAntiAbusoException;
import java.time.LocalDateTime;



@Component
@Order(3)
public class CuotaDiariaRegla implements ReglaAntiAbuso{

    private final IntentoEnvioRepository repository;

    public CuotaDiariaRegla(IntentoEnvioRepository repository) {
    this.repository = repository;
}
    @Override 
    public void validar (SolicitudReporte solicitud, String ipHash){

    long intentosHoy = repository.countByIpHashAndResultadoAndFechaAfter(
    ipHash,
    "PERMITIDO",
    LocalDateTime.now().minusHours(24)
    );
    if (intentosHoy >= 15) {
    throw new ReglaAntiAbusoException(
        "Has superado el límite diario de 15 reportes. Inténtalo mañana ;D",
        86400
        );
        }
    }
}