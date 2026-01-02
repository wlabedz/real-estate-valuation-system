package pl.wojtek.bt.dto;

import jakarta.validation.constraints.NotBlank;

import java.util.UUID;

public record UserDto(@NotBlank String username,
                      @NotBlank String name,
                      @NotBlank String surname,
                      @NotBlank String mail,
                      String photo) {
}
