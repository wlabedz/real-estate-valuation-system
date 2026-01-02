package pl.wojtek.bt.controller;

import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import pl.wojtek.bt.dto.GeocodeRequestDto;
import pl.wojtek.bt.dto.GeocodeResponseDto;
import pl.wojtek.bt.dto.QuestionDto;
import pl.wojtek.bt.exceptions.GeocodingException;
import pl.wojtek.bt.service.GeocodingService;
import pl.wojtek.bt.service.QuestionService;

@RestController
@RequestMapping("/api")
public class GeocodingController {

    private final GeocodingService geocodingService;

    @Autowired
    public GeocodingController(GeocodingService geocodingService) {
        this.geocodingService = geocodingService;
    }

    @PostMapping("/geocode")
    public ResponseEntity<GeocodeResponseDto> geocode(@RequestBody @Valid GeocodeRequestDto geocodeRequestDto) throws GeocodingException {
        GeocodeResponseDto response = geocodingService.geocode(geocodeRequestDto.message());
        return ResponseEntity.ok(response);
    }



}
