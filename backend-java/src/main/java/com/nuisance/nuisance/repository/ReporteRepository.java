package com.nuisance.nuisance.repository;

import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import java.time.LocalDateTime;

import com.nuisance.nuisance.model.Reporte;

@Repository
public interface ReporteRepository extends JpaRepository<Reporte, Long> {

 @Query("""
        SELECT COUNT(r) > 0 FROM Reporte r
        WHERE r.categoria = :categoria
          AND LOWER(r.descripcion) = LOWER(:descripcion)
          AND r.latitud BETWEEN :latMin AND :latMax
          AND r.longitud BETWEEN :lonMin AND :lonMax
          AND r.fechaCreacion > :fechaLimite
    """)
    boolean yaExisteEnZona(
        @Param("categoria") String categoria,
        @Param("descripcion") String descripcion,
        @Param("latMin") Double latMin,
        @Param("latMax") Double latMax,
        @Param("lonMin") Double lonMin,
        @Param("lonMax") Double lonMax,
        @Param("fechaLimite") LocalDateTime fechaLimite
    );
}