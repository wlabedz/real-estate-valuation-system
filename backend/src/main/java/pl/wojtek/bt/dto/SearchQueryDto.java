package pl.wojtek.bt.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

import java.util.Map;

public record SearchQueryDto(@NotNull boolean all) {
}