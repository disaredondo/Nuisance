package com.nuisance.nuisance.antiabuso;

import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import com.nuisance.nuisance.dto.SolicitudReporte;
import com.nuisance.nuisance.repository.IntentoEnvioRepository;
import com.nuisance.nuisance.exception.ReglaAntiAbusoException;
import java.time.LocalDateTime;

@Component
@Order(2)
public class CooldownRegla implements ReglaAntiAbuso {

    private final IntentoEnvioRepository repository;

    public CooldownRegla(IntentoEnvioRepository repository) {
        this.repository = repository;
    }

    @Override
    public void validar(SolicitudReporte solicitud, String ipHash) {
        repository.findFirstByIpHashAndResultadoOrderByFechaDesc(ipHash, "PERMITIDO")
            .ifPresent(ultimo -> {
                LocalDateTime puedeEnviarDesde = ultimo.getFecha().plusMinutes(5);
                if (LocalDateTime.now().isBefore(puedeEnviarDesde)) {
                    long segundosRestantes = java.time.Duration.between(LocalDateTime.now(), puedeEnviarDesde).getSeconds();
                    throw new ReglaAntiAbusoException(
                        "Espera al menos 5 minutos antes de enviar otro reporte :p",
                        Math.max(1, segundosRestantes)
                    );
                }
            });
    } //

    @Override
    public String codigoRechazo() {
        return "RECHAZADO_COOLDOWN";
    }
}