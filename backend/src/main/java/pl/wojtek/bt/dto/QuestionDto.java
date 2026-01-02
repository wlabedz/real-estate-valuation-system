package pl.wojtek.bt.dto;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;

public record QuestionDto(@NotBlank @Email String mail,
                          @NotBlank String message) {
}
