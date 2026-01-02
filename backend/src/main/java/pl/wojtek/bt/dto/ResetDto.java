package pl.wojtek.bt.dto;

import jakarta.validation.constraints.NotBlank;

public record ResetDto(
        @NotBlank String token,
        @NotBlank String newPassword
){}