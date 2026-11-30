package com.nuisance.nuisance.repository;

import java.time.LocalDateTime;
import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import com.nuisance.nuisance.model.IntentoEnvio;

@Repository
public interface IntentoEnvioRepository extends JpaRepository<IntentoEnvio, Long> {
    Optional<IntentoEnvio> findFirstByIpHashAndResultadoOrderByFechaDesc(String ipHash, String resultado);  //corrigiendo error de bug q contabilizaba los no permitidos 

    long countByIpHashAndResultadoAndFechaAfter(String ipHash, String resultado, LocalDateTime fechaLimite);
}