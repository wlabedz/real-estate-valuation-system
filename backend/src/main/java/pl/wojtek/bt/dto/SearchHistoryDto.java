package pl.wojtek.bt.dto;

import jakarta.validation.constraints.NotBlank;

import java.time.LocalDateTime;
import java.util.Map;

public record SearchHistoryDto(double price,
                               LocalDateTime createdAt) {
}