package com.nuisance.nuisance.antiabuso;

import com.nuisance.nuisance.dto.SolicitudReporte;
import com.nuisance.nuisance.exception.ReglaAntiAbusoException;
import com.nuisance.nuisance.model.IntentoEnvio;
import com.nuisance.nuisance.repository.IntentoEnvioRepository;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.time.LocalDateTime;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class CooldownReglaTest {

    @Mock
    private IntentoEnvioRepository repository;

    @InjectMocks
    private CooldownRegla regla;

    @Test
    void debeBloquearSiHanPasadoMenosDe5Minutos() {
        // 1. Preparamos un intento permitido ocurrido hace 2 minutos
        IntentoEnvio intentoReciente = new IntentoEnvio();
        intentoReciente.setFecha(LocalDateTime.now().minusMinutes(2));

        when(repository.findFirstByIpHashAndResultadoOrderByFechaDesc("hash123", "PERMITIDO"))
            .thenReturn(Optional.of(intentoReciente));

        // 2. Ejecutamos y verificamos que lanza ReglaAntiAbusoException con ~180s de espera
        ReglaAntiAbusoException ex = assertThrows(
            ReglaAntiAbusoException.class,
            () -> regla.validar(new SolicitudReporte(), "hash123")
        );

        assertTrue(ex.getSegundosEspera() > 170 && ex.getSegundosEspera() <= 180);
    }

    @Test
    void debePermitirSiYaPasaronMasDe5Minutos() {
        IntentoEnvio intentoAntiguo = new IntentoEnvio();
        intentoAntiguo.setFecha(LocalDateTime.now().minusMinutes(6));

        when(repository.findFirstByIpHashAndResultadoOrderByFechaDesc("hash123", "PERMITIDO"))
            .thenReturn(Optional.of(intentoAntiguo));

        assertDoesNotThrow(() -> regla.validar(new SolicitudReporte(), "hash123"));
    }
}