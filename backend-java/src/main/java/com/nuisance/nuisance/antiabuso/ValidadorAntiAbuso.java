package com.nuisance.nuisance.antiabuso;

import com.nuisance.nuisance.dto.SolicitudReporte;
import com.nuisance.nuisance.exception.ReglaAntiAbusoException;
import com.nuisance.nuisance.model.IntentoEnvio;
import com.nuisance.nuisance.repository.IntentoEnvioRepository;
import org.springframework.stereotype.Component;
import java.util.List;

@Component
public class ValidadorAntiAbuso {

    private final List<ReglaAntiAbuso> reglas;
    private final IntentoEnvioRepository intentoRepository;

    public ValidadorAntiAbuso(List<ReglaAntiAbuso> reglas, IntentoEnvioRepository intentoRepository) {
        this.reglas = reglas;
        this.intentoRepository = intentoRepository;
    }

    public void validar(SolicitudReporte solicitud, String ipHash) {
    for (ReglaAntiAbuso regla : reglas) {
        try {
            regla.validar(solicitud, ipHash);
        } catch (ReglaAntiAbusoException | IllegalArgumentException ex) {
            IntentoEnvio intentoRechazado = new IntentoEnvio();
            intentoRechazado.setIpHash(ipHash);
            intentoRechazado.setResultado(regla.codigoRechazo());
            intentoRepository.save(intentoRechazado);
            throw ex;
        }
    }
}
    public void registrarPermitido(String ipHash) {
        IntentoEnvio intentobien = new IntentoEnvio();
        intentobien.setIpHash(ipHash);
        intentobien.setResultado("PERMITIDO");
        intentoRepository.save(intentobien);
    }
}