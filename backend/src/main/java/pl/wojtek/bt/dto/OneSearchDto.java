package pl.wojtek.bt.dto;

import java.util.List;
import java.util.Map;
import java.util.UUID;

public record OneSearchDto(UUID id,
                           int active,
                           String location,
                           double latitude,
                           double longitude,
                           double area,
                           int numberOfRooms,
                           int floor,
                           String buildingType,
                           int year,
                           String condition,
                           String marketType,
                           double current_price,
                           int trend,
                           double prc,
                           Map<String, Boolean> equipment,
                           Map<String, Boolean> safety,
                           Map<String, Boolean> media,
                           Map<String, Boolean> additionalSpace,
                           List<SearchHistoryDto> historyList
) {
}