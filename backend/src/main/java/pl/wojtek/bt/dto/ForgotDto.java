package pl.wojtek.bt.dto;

import jakarta.validation.constraints.NotBlank;

public record ForgotDto(
        @NotBlank String mail
){}