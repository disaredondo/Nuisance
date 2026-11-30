package com.nuisance.nuisance.antiabuso;

import com.nuisance.nuisance.dto.SolicitudReporte;
import com.nuisance.nuisance.exception.ReglaAntiAbusoException;
import com.nuisance.nuisance.model.IntentoEnvio;
import com.nuisance.nuisance.repository.IntentoEnvioRepository;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;

import java.time.Duration;
import java.time.LocalDateTime;
import java.util.Optional;

@Component
@Order(3)
public class CuotaDiariaRegla implements ReglaAntiAbuso {

    private final IntentoEnvioRepository repository;

    public CuotaDiariaRegla(IntentoEnvioRepository repository) {
        this.repository = repository;
    }

    @Override
    public void validar(SolicitudReporte solicitud, String ipHash) {
        LocalDateTime hace24Horas = LocalDateTime.now().minusHours(24);

        // 1. Comprobar si ya tiene un bloqueo activo de 24 h
        Optional<IntentoEnvio> bloqueoActivo = repository
            .findFirstByIpHashAndResultadoOrderByFechaDesc(ipHash, "BLOQUEADO");

        if (bloqueoActivo.isPresent()) {
            LocalDateTime finBloqueo = bloqueoActivo.get().getFecha().plusHours(24);
            long segundosRestantes = Duration.between(LocalDateTime.now(), finBloqueo).getSeconds();
            if (segundosRestantes > 0) {
                throw new ReglaAntiAbusoException(
                    "Has alcanzado el límite diario de 15 reportes. Bloqueo activo.",
                    segundosRestantes
                );
            }
        }

        // 2. Contar reportes permitidos en las últimas 24 h
        long enviosHoy = repository.countByIpHashAndResultadoAndFechaAfter(
            ipHash, "PERMITIDO", hace24Horas
        );

        if (enviosHoy >= 15) {
            IntentoEnvio bloqueo = new IntentoEnvio();
            bloqueo.setIpHash(ipHash);
            bloqueo.setResultado("BLOQUEADO");
            repository.save(bloqueo);

            throw new ReglaAntiAbusoException(
                "Has alcanzado el límite diario de 15 reportes. Bloqueado durante 24 horas.",
                86400
            );
        }
    }

    @Override
    public String codigoRechazo() {
        return "RECHAZADO_CUOTA";
    }
}