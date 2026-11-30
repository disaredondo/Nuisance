package com.nuisance.nuisance.antiabuso;

import com.nuisance.nuisance.dto.SolicitudReporte;
import com.nuisance.nuisance.exception.ReglaAntiAbusoException;
import com.nuisance.nuisance.repository.IntentoEnvioRepository;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.time.LocalDateTime;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class CuotaDiariaReglaTest {

    @Mock
    private IntentoEnvioRepository repository;

    @InjectMocks
    private CuotaDiariaRegla regla;

    @Test
    void debeBloquearAlAlcanzar15Intentos() {
        when(repository.findFirstByIpHashAndResultadoOrderByFechaDesc("hash123", "BLOQUEADO"))
            .thenReturn(Optional.empty());

        when(repository.countByIpHashAndResultadoAndFechaAfter(
            eq("hash123"), eq("PERMITIDO"), any(LocalDateTime.class)
        )).thenReturn(15L);

        ReglaAntiAbusoException ex = assertThrows(
            ReglaAntiAbusoException.class,
            () -> regla.validar(new SolicitudReporte(), "hash123")
        );

        assertEquals(86400, ex.getSegundosEspera());
    }

    @Test
    void debePermitirConMenosDe15Intentos() {
        when(repository.findFirstByIpHashAndResultadoOrderByFechaDesc("hash123", "BLOQUEADO"))
            .thenReturn(Optional.empty());

        when(repository.countByIpHashAndResultadoAndFechaAfter(
            eq("hash123"), eq("PERMITIDO"), any(LocalDateTime.class)
        )).thenReturn(14L);

        assertDoesNotThrow(() -> regla.validar(new SolicitudReporte(), "hash123"));
    }
}