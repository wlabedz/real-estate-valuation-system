package pl.wojtek.bt.service;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.util.UriComponentsBuilder;
import pl.wojtek.bt.dto.GeocodeResponseDto;

import org.springframework.http.*;
import pl.wojtek.bt.exceptions.GeocodingException;

import java.util.List;
import java.util.Map;

@Service
public class GeocodingService {
    public GeocodeResponseDto geocode(String address) throws GeocodingException {
        RestTemplate restTemplate = new RestTemplate();

        String url = UriComponentsBuilder
                .fromHttpUrl("https://nominatim.openstreetmap.org/search")
                .queryParam("q", address)
                .queryParam("format", "json")
                .queryParam("limit", "1")
                .build()
                .toUriString();

        var headers = new HttpHeaders();
        headers.set("User-Agent", "MySpringApp");

        var entity = new HttpEntity<>(headers);

        var response = restTemplate.exchange(
                url,
                org.springframework.http.HttpMethod.GET,
                entity,
                List.class
        );

        var list = (List<Map<String, Object>>) response.getBody();
        if (list == null || list.isEmpty()) {
            throw new GeocodingException("No results found");
        }

        var result = list.get(0);
        double lat = Double.parseDouble((String) result.get("lat"));
        double lon = Double.parseDouble((String) result.get("lon"));

        return new GeocodeResponseDto(lat, lon);
    }
}
