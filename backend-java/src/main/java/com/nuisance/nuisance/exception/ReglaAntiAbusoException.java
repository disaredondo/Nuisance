package com.nuisance.nuisance.exception;

public class ReglaAntiAbusoException extends RuntimeException{    
    private final long segundosEspera;

    public ReglaAntiAbusoException(String mensaje, long segundosEspera){
        super(mensaje);
        this.segundosEspera = segundosEspera;

    }

    public long getSegundosEspera()
    {return segundosEspera; }
}