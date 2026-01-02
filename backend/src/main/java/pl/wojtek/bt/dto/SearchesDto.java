package pl.wojtek.bt.dto;


import java.util.List;
import java.util.UUID;

public record SearchesDto(
        UUID user,
        List<OneSearchDto> searches
) {
}