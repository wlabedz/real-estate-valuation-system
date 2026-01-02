package pl.wojtek.bt.dto;

import jakarta.validation.constraints.NotBlank;

public record UserLPatchDto(@NotBlank String username,
                            @NotBlank String name,
                            @NotBlank String surname,
                            @NotBlank String role,
                            Boolean deletePhoto
) {

}
