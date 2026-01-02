package pl.wojtek.bt.dto;

import jakarta.validation.constraints.NotBlank;

public record GeocodeRequestDto(@NotBlank String message) {

}