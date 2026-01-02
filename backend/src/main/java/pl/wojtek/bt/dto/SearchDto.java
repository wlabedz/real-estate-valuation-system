package pl.wojtek.bt.dto;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;

import java.time.LocalDateTime;
import java.util.Map;
import java.util.UUID;

public record SearchDto(@NotBlank String location,
                        double latitude,
                        double longitude,
                        double area,
                        int numberOfRooms,
                        int floor,
                        int maxFloor,
                        int year,
                        int rent,
                        @NotBlank String marketType,
                        @NotBlank String condition,
                        @NotBlank String heating,
                        @NotBlank String buildingType,
                        Map<String, Boolean> equipment,
                        Map<String, Boolean> safety,
                        Map<String, Boolean> media,
                        Map<String, Boolean> additionalSpace

) {
}