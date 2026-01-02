package pl.wojtek.bt.dto;

import jakarta.validation.constraints.NotBlank;

import java.time.LocalDateTime;
import java.util.UUID;

public record QuestionsResponseDto(
        @NotBlank UUID id,
        @NotBlank LocalDateTime createdAt,
        @NotBlank String status,
        @NotBlank String question,
        @NotBlank String mail,

        String response,
        String respondent_username,
        LocalDateTime respondedAt
        ) {
}