package com.nuisance.nuisance.controller;

import com.nuisance.nuisance.repository.AnalisisRepository;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/analisis")
public class AnalisisController {

    private final AnalisisRepository repository;

    public AnalisisController(AnalisisRepository repository) {
        this.repository = repository;
    }

    @GetMapping(value = "/{tipo}", produces = MediaType.APPLICATION_JSON_VALUE)
    public ResponseEntity<String> obtenerUltimoAnalisis(@PathVariable String tipo) {
        String json = repository.obtenerUltimoAnalisisJson(tipo);
        if (json == null || json.isBlank()) {
            return ResponseEntity.notFound().build();
        }
        return ResponseEntity.ok(json);
    }
}