package pl.wojtek.bt.dto;

import jakarta.validation.constraints.NotBlank;

public record GeocodeResponseDto(@NotBlank double lat, @NotBlank double lon) {

}