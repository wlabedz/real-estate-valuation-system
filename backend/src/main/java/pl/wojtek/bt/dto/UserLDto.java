package pl.wojtek.bt.dto;

import jakarta.validation.constraints.NotBlank;

public record UserLDto(@NotBlank String username,
                       @NotBlank String name,
                       @NotBlank String surname,
                       @NotBlank String mail,
                       @NotBlank String role,
                       String photo) {
}
