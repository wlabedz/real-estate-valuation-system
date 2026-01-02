package pl.wojtek.bt.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

import java.time.LocalDateTime;
import java.util.UUID;

public record ResponseDto(
        @NotNull UUID question,
        @NotBlank String message
        ) {
}