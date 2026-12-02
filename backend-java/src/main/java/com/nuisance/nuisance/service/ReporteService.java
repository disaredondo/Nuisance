package com.nuisance.nuisance.service;

import com.nuisance.nuisance.antiabuso.ValidadorAntiAbuso;
import com.nuisance.nuisance.dominio.*;
import com.nuisance.nuisance.dto.SolicitudReporte;
import com.nuisance.nuisance.model.Reporte;
import com.nuisance.nuisance.repository.ReporteRepository;
import org.springframework.stereotype.Service;
import java.util.List;

@Service
public class ReporteService {

    private final ReporteRepository repository;
    private final ValidadorAntiAbuso validadorAntiAbuso;

    public ReporteService(
            ReporteRepository repository,
            ValidadorAntiAbuso validadorAntiAbuso) {
        this.repository = repository;
        this.validadorAntiAbuso = validadorAntiAbuso;
    }

    public Reporte crearReporte(SolicitudReporte solicitud, String ipHash) {
        if (solicitud.getCategoria() == null || solicitud.getCategoria().isBlank()) {
            throw new IllegalArgumentException("La categoria es obligatoria");
        }

        // 1. Pasa el filtro anti-abuso (si falla algo, lanza excepcion y registra RECHAZADO)
        validadorAntiAbuso.validar(solicitud, ipHash);

        // 2. Construye y valida el objeto de dominio
        Ubicacion ubicacion = new Ubicacion(
            solicitud.getLatitud(),
            solicitud.getLongitud()
        );

        ReporteDominio reporteDominio = switch (solicitud.getCategoria().trim().toUpperCase()) {
            case "RUIDO" -> new ReporteRuido(
                solicitud.getDescripcion(),
                ubicacion,
                solicitud.getEnHorarioNocturno() != null ? solicitud.getEnHorarioNocturno() : false
            );
            case "BASURA" -> new ReporteBasura(
                solicitud.getDescripcion(),
                ubicacion,
                solicitud.getTipoResiduo(),
                solicitud.getContenedorDesbordado() != null ? solicitud.getContenedorDesbordado() : false
            );
            case "MOBILIARIO_ROTO" -> new ReporteMobiliarioRoto(
                solicitud.getDescripcion(),
                ubicacion,
                solicitud.getTipoElemento(),
                solicitud.getPeligroInminente() != null ? solicitud.getPeligroInminente() : false
            );
            default -> throw new IllegalArgumentException("Categoria no valida, ingrese una correcta: " + solicitud.getCategoria());
        };

        reporteDominio.validar();

        // 3. Guarda el reporte en PostgreSQL y registra el intento como PERMITIDO
        Reporte entidad = new Reporte();
        entidad.setCategoria(reporteDominio.categoria());
        entidad.setDescripcion(reporteDominio.getDescripcion().trim());
        entidad.setUbicacion(reporteDominio.getUbicacion());
        entidad.setEstado(reporteDominio.getEstado());
        entidad.setDetallesJson(reporteDominio.detalles());

        Reporte guardado = repository.save(entidad);

        validadorAntiAbuso.registrarPermitido(ipHash);

        return guardado;
    }

    public List<Reporte> listarReportes() {
        return repository.findAllByOrderByFechaCreacionDesc();
    }
}