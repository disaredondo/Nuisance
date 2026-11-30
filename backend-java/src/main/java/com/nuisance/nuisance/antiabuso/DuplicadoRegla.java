package com.nuisance.nuisance.antiabuso;

import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import com.nuisance.nuisance.dto.SolicitudReporte;
import com.nuisance.nuisance.repository.ReporteRepository;
import java.time.LocalDateTime;

@Component
@Order(4)
public class DuplicadoRegla implements ReglaAntiAbuso {

    private final ReporteRepository repository;
    private static final double MARGEN_ZONA = 0.001;

    public DuplicadoRegla(ReporteRepository repository) {
        this.repository = repository;
    }

    @Override
    public void validar(SolicitudReporte solicitud, String ipHash) {
        if (solicitud.getLatitud() == null || solicitud.getLongitud() == null) {
        return;}
        double margenLon = MARGEN_ZONA / Math.cos(Math.toRadians(solicitud.getLatitud()));

        boolean yaExiste = repository.yaExisteEnZona(
            solicitud.getCategoria().trim().toUpperCase(),
            solicitud.getDescripcion() != null ? solicitud.getDescripcion().trim() : "",

            solicitud.getLatitud() - MARGEN_ZONA,
            solicitud.getLatitud() + MARGEN_ZONA,
            solicitud.getLongitud() - margenLon,
            solicitud.getLongitud() + margenLon,
            LocalDateTime.now().minusHours(24)
        );

        if (yaExiste) {
            throw new IllegalArgumentException("Ya existe un reporte idéntico registrado recientemente");
        }
    }
}   