package com.nuisance.nuisance.repository;

import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import java.time.LocalDateTime;
import java.util.List;

import com.nuisance.nuisance.model.Reporte;

/**
 * ReporteRepository
 */
@Repository
public interface ReporteRepository extends JpaRepository<Reporte, Long> {

    List<Reporte> findAllByOrderByFechaCreacionDesc();

    @Query("""
        SELECT COUNT(r) > 0 FROM Reporte r
        WHERE r.categoria = :categoria
          AND LOWER(TRIM(r.descripcion)) = LOWER(TRIM(:descripcion))
          AND r.fechaCreacion > :desde
          AND ABS(r.ubicacion.latitud - :latitud) < 0.0005
          AND ABS(r.ubicacion.longitud - :longitud) < 0.0005
    """)
    boolean yaExisteEnZona(
        @Param("categoria") String categoria,
        @Param("descripcion") String descripcion,
        @Param("latitud") Double latitud,
        @Param("longitud") Double longitud,
        @Param("desde") LocalDateTime desde
    );

    @Query(value = """
        SELECT CAST(datos_json AS text)
        FROM analisis_resultados
        WHERE UPPER(tipo_analisis) = UPPER(:tipo)
        ORDER BY fecha_generacion DESC
        LIMIT 1
        """, nativeQuery = true)
    String obtenerUltimoAnalisisJson(@Param("tipo") String tipo);
}