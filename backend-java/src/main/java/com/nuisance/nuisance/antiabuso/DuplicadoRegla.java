package com.nuisance.nuisance.antiabuso;

import com.nuisance.nuisance.dto.SolicitudReporte;
import com.nuisance.nuisance.repository.ReporteRepository;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;

import java.time.LocalDateTime;

@Component
@Order(4)
public class DuplicadoRegla implements ReglaAntiAbuso {

    private final ReporteRepository repository;

    public DuplicadoRegla(ReporteRepository repository) {
        this.repository = repository;
    }

    @Override
    public void validar(SolicitudReporte solicitud, String ipHash) {
        if (solicitud.getLatitud() == null || solicitud.getLongitud() == null) {
            return;
        }

        String descripcionLimpia = solicitud.getDescripcion() != null ? solicitud.getDescripcion().trim() : "";

        boolean duplicado = repository.yaExisteEnZona(
            solicitud.getCategoria().trim().toUpperCase(),
            descripcionLimpia,
            solicitud.getLatitud(),
            solicitud.getLongitud(),
            LocalDateTime.now().minusHours(24)
        );

        if (duplicado) {
            throw new IllegalArgumentException("Ya existe un reporte idéntico en esta misma zona en las últimas 24 horas.");
            }
        }
        @Override
        public String codigoRechazo() {
            return "RECHAZADO_DUPLICADO";
    }
}