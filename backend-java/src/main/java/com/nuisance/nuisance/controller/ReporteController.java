package com.nuisance.nuisance.controller;

import org.springframework.web.bind.annotation.*;
import com.nuisance.nuisance.antiabuso.IpHasher;
import com.nuisance.nuisance.dto.SolicitudReporte;
import com.nuisance.nuisance.model.Reporte;
import com.nuisance.nuisance.service.ReporteService;
import jakarta.servlet.http.HttpServletRequest;

@RestController
@RequestMapping("/reportes")
public class ReporteController {

    private final ReporteService service;
    private final IpHasher ipHasher;

    public ReporteController(ReporteService service, IpHasher ipHasher) {
        this.service = service;
        this.ipHasher = ipHasher;
    }

    @PostMapping
    public Reporte crearReporte(@RequestBody SolicitudReporte solicitud, HttpServletRequest request) {
        String ipHash = ipHasher.hash(request);
        return service.crearReporte(solicitud, ipHash);
    }
}