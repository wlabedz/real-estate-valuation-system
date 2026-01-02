package pl.wojtek.bt.dto;

import jakarta.validation.constraints.NotBlank;

public record UserPatchDto(@NotBlank String name,
                           @NotBlank String surname) {

}
