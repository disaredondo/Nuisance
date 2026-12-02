package com.nuisance.nuisance.repository;

import com.nuisance.nuisance.model.Reporte;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

@Repository
public interface AnalisisRepository extends JpaRepository<Reporte, Long> {

    @Query(value = """
        SELECT CAST(datos_json AS text)
        FROM analisis_resultados
        WHERE UPPER(tipo_analisis) = UPPER(:tipo)
        ORDER BY fecha_generacion DESC
        LIMIT 1
        """, nativeQuery = true)
    String obtenerUltimoAnalisisJson(@Param("tipo") String tipo);
}