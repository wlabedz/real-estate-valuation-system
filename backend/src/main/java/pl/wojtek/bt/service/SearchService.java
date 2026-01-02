package pl.wojtek.bt.service;


import jakarta.servlet.http.HttpServletRequest;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import pl.wojtek.bt.dto.*;
import pl.wojtek.bt.exceptions.InvalidToken;
import pl.wojtek.bt.exceptions.SearchNotFoundException;
import pl.wojtek.bt.exceptions.UserNotFoundException;
import pl.wojtek.bt.model.Search;
import pl.wojtek.bt.model.SearchHistory;
import pl.wojtek.bt.model.UserEntity;
import pl.wojtek.bt.repository.SearchHistoryRepository;
import pl.wojtek.bt.repository.SearchRepository;
import pl.wojtek.bt.repository.UserRepository;
import pl.wojtek.bt.security.JWTGenerator;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.concurrent.ThreadLocalRandom;

import java.util.*;
import java.util.stream.Collectors;

@Service
public class SearchService {

    private final SearchRepository searchRepository;
    private final SearchHistoryRepository searchHistoryRepository;
    private final JWTGenerator jwtGenerator;
    private final UserRepository userRepository;
    private final RestTemplate restTemplate;

    @Autowired
    public SearchService(SearchRepository searchRepository,
                         SearchHistoryRepository searchHistoryRepository,
                         JWTGenerator jwtGenerator,
                         UserRepository userRepository,
                         RestTemplate restTemplate){
        this.searchRepository = searchRepository;
        this.searchHistoryRepository = searchHistoryRepository;
        this.jwtGenerator = jwtGenerator;
        this.userRepository = userRepository;
        this.restTemplate = restTemplate;
    }

    public SearchHistory addSearch(SearchDto searchDto, HttpServletRequest request) throws InvalidToken, UserNotFoundException{

        UserEntity user = getUserFromToken(request);

        UUID id = user.getId();

        Search newSearch = new Search(id, searchDto.location(),
                searchDto.latitude(), searchDto.longitude(),
                searchDto.area(), searchDto.numberOfRooms(),
                searchDto.floor(), searchDto.maxFloor(),
                searchDto.year(), searchDto.rent(),
                searchDto.buildingType(), searchDto.condition(),
                searchDto.marketType(), searchDto.heating(), searchDto.equipment(),
                searchDto.safety(), searchDto.media(), searchDto.additionalSpace());

        Search addedSearch = searchRepository.save(newSearch);
        SearchHistory searchHistory = new SearchHistory(addedSearch.getId(), getSearchPrice(searchDto));

        return searchHistoryRepository.save(searchHistory);
    }

    public Map<String, String> getPlots(SearchDto searchDto){
        ApartmentsQueryDto apartmentsQueryDto = fromSearchDto(searchDto);

        Map<String, Object> requestBody = new HashMap<>();
        requestBody.put("apartment_features", apartmentsQueryDto);
        requestBody.put("address", searchDto.location());

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);

        HttpEntity<Map<String, Object>> entity = new HttpEntity<>(requestBody, headers);

        String url = "http://127.0.0.1:5001/analyze";

        try {
            ResponseEntity<Map> response = restTemplate.exchange(
                    url,
                    HttpMethod.POST,
                    entity,
                    Map.class
            );

            if (response.getStatusCode().is2xxSuccessful() && response.getBody() != null) {
                Object barPlot = response.getBody().get("shap_bar_plot");
                Object waterfallPlot = response.getBody().get("shap_waterfall_plot");
                if (barPlot != null && waterfallPlot != null) {
                    Map<String, String> plots = new HashMap<>();

                    plots.put("bar_plot", barPlot.toString());
                    plots.put("waterfall_plot", waterfallPlot.toString());
                    return plots;
                }
            }
        } catch (Exception e) {
            System.out.println(e.toString());
        }

        return null;
    }


    public double getSearchPrice(SearchDto searchDto) {
        double min = 1_000_000;
        double max = 2_000_000;
        double randomValue = ThreadLocalRandom.current().nextDouble(min, max);

        ApartmentsQueryDto apartmentsQueryDto = fromSearchDto(searchDto);

        Map<String, Object> requestBody = new HashMap<>();
        requestBody.put("apartment_features", apartmentsQueryDto);
        requestBody.put("address", searchDto.location());

        System.out.println(requestBody);
        System.out.println(searchDto);

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);

        HttpEntity<Map<String, Object>> entity = new HttpEntity<>(requestBody, headers);

        String url = "http://127.0.0.1:5001/predict";

        try {
            ResponseEntity<Map> response = restTemplate.exchange(
                    url,
                    HttpMethod.POST,
                    entity,
                    Map.class
            );

            if (response.getStatusCode().is2xxSuccessful() && response.getBody() != null) {
                Object predictedPrice = response.getBody().get("predicted_price");
                if (predictedPrice != null) {
                    BigDecimal rounded = new BigDecimal(predictedPrice.toString())
                            .setScale(2, RoundingMode.HALF_UP);
                    return rounded.doubleValue();
                }
            }
        } catch (Exception e) {
            System.out.println(e.toString());
        }


        BigDecimal rounded = BigDecimal.valueOf(randomValue).setScale(2, RoundingMode.HALF_UP);
        return rounded.doubleValue();
    }


    private UserEntity getUserFromToken(HttpServletRequest request) throws InvalidToken, UserNotFoundException {
        String token = request.getHeader(HttpHeaders.AUTHORIZATION);

        if (token != null && token.startsWith("Bearer ")) {
            token = token.substring(7);
        } else {
            throw new InvalidToken("Token body does not comply with assumed format and therefore cannot be validated");
        }

        String username = jwtGenerator.getUsernameFromJWT(token);
        UserEntity user;

        user = userRepository.findByUsername(username).orElse(null);
        if(user == null){
            throw new UserNotFoundException("User could not have been found.");
        }

        return user;
    }

    public SearchesDto archive(UUID id, HttpServletRequest request) throws InvalidToken, SearchNotFoundException {
        UserEntity user = getUserFromToken(request);

        Search searchToArchive = searchRepository.findById(id).orElse(null);

        if(searchToArchive != null){
            if(!Objects.equals(String.valueOf(user.getId()), String.valueOf(searchToArchive.getUser()))){
                throw new InvalidToken("This resource does not belong to the submitting user");
            }
            else{
                searchToArchive.setActive(0);
                searchRepository.save(searchToArchive);

                return getAllUsersSearches(new SearchQueryDto(false), request);
            }
        }else{
            throw new SearchNotFoundException();
        }
    }

    public SearchesDto unarchive(UUID id, HttpServletRequest request) throws InvalidToken, SearchNotFoundException {
        UserEntity user = getUserFromToken(request);

        Search searchToUnarchive = searchRepository.findById(id).orElse(null);

        if(searchToUnarchive != null){
            if(!Objects.equals(String.valueOf(user.getId()), String.valueOf(searchToUnarchive.getUser()))){
                throw new InvalidToken("This resource does not belong to the submitting user");
            }
            else{
                searchToUnarchive.setActive(1);
                searchRepository.save(searchToUnarchive);

                return getAllUsersSearches(new SearchQueryDto(false), request);
            }
        }else{
            throw new SearchNotFoundException();
        }
    }

    public SearchesDto request(UUID id, HttpServletRequest request) throws InvalidToken, SearchNotFoundException {
        UserEntity user = getUserFromToken(request);

        Search searchToUpdate = searchRepository.findById(id).orElse(null);

        if(searchToUpdate != null){
            if(!Objects.equals(String.valueOf(user.getId()), String.valueOf(searchToUpdate.getUser()))){
                throw new InvalidToken("This resource does not belong to the submitting user");
            }else{
                SearchDto searchDto = new SearchDto(
                        searchToUpdate.getLocation(),
                        searchToUpdate.getLatitude(),
                        searchToUpdate.getLongitude(),
                        searchToUpdate.getArea(),
                        searchToUpdate.getNumberOfRooms(),
                        searchToUpdate.getFloor(),
                        searchToUpdate.getMaxFloor(),
                        searchToUpdate.getYear(),
                        searchToUpdate.getRent(),
                        searchToUpdate.getMarketType(),
                        searchToUpdate.getCondition(),
                        searchToUpdate.getHeating(),
                        searchToUpdate.getBuildingType(),
                        Map.of(
                                "winda_bool", searchToUpdate.isHasLift(),
                                "meble_bool", searchToUpdate.isFurnished(),
                                "klimatyzacja_bool", searchToUpdate.isHasAC(),
                                "kuchenka_bool", searchToUpdate.isHasStove(),
                                "piekarnik_bool", searchToUpdate.isHasOven(),
                                "zmywarka_bool", searchToUpdate.isHasDishwasher(),
                                "pralka_bool", searchToUpdate.isHasWashingMachine(),
                                "telewizor_bool", searchToUpdate.isHasTV(),
                                "lodówka_bool", searchToUpdate.isHasFridge()
                        ),
                        Map.of(
                                "rolety antywłamaniowe_bool", searchToUpdate.isHasRollers(),
                                "drzwi / okna antywłamaniowe_bool", searchToUpdate.isHasSafetyDoors(),
                                "domofon / wideofon_bool", searchToUpdate.isHasIntercom(),
                                "monitoring / ochrona_bool", searchToUpdate.isHasCCTV(),
                                "system alarmowy_bool", searchToUpdate.isHasAlarm(),
                                "teren zamknięty_bool", searchToUpdate.isGated()
                        ),
                        Map.of(
                                "internet_bool", searchToUpdate.isHasInternet(),
                                "telewizja kablowa_bool", searchToUpdate.isHasTVMedia()
                        ),
                        Map.of(
                                "balkon_bool", searchToUpdate.isHasBalcony(),
                                "pom. użytkowe_bool", searchToUpdate.isHasStorageRoom(),
                                "garaż/miejsce parkingowe_bool", searchToUpdate.isHasParking(),
                                "piwnica_bool", searchToUpdate.isHasBasement(),
                                "ogródek_bool", searchToUpdate.isHasGarden(),
                                "taras_bool", searchToUpdate.isHasTerrace()
                        )
                );
                double newPrice = getSearchPrice(searchDto);

                SearchHistory newSearchHistory = new SearchHistory(searchToUpdate.getId(),newPrice);
                searchHistoryRepository.save(newSearchHistory);

                return getAllUsersSearches(new SearchQueryDto(false), request);
            }
        }else{
            throw new SearchNotFoundException();
        }
    }

    public SearchesDto getAllUsersSearches(SearchQueryDto searchQueryDto, HttpServletRequest request) throws InvalidToken{
        UserEntity user = getUserFromToken(request);

        List<Search> searchesForUser;
        if(searchQueryDto.all()){
            searchesForUser = searchRepository.findAllByUser(user.getId());
        }else{
            searchesForUser = searchRepository.findAllByUserAndActive(user.getId(),1);
        }

        List<OneSearchDto> oneSearchDtos = searchesForUser.stream().map(this::mapToOneDto).toList();

        return new SearchesDto(user.getId(),oneSearchDtos);
    }

    private OneSearchDto mapToOneDto(Search search) {
        List<SearchHistory> history = searchHistoryRepository.findAllBySearch(search.getId());

        OptionalDouble latestPrice = history.stream()
                .max(Comparator.comparing(SearchHistory::getCreatedAt))
                .map(SearchHistory::getPrice)
                .stream()
                .mapToDouble(Double::doubleValue)
                .findFirst();

        double priceTrend = getPriceTrend(history);

        int trend = 0;
        if(priceTrend < 0){
            trend = -1;
        }else if(priceTrend > 0){
            trend = 1;
        }
        double price = latestPrice.orElse(0.0);

        Map<String, Boolean> equipment = Map.of(
                "Lift", search.isHasLift(),
                "Furnished", search.isFurnished(),
                "Air Conditioning", search.isHasAC(),
                "Stove", search.isHasStove(),
                "Oven", search.isHasOven(),
                "Dishwasher", search.isHasDishwasher(),
                "Washing Machine", search.isHasWashingMachine(),
                "TV", search.isHasTV(),
                "Fridge", search.isHasFridge()
        );

        Map<String, Boolean> safety = Map.of(
                "Security roller shutters", search.isHasRollers(),
                "Burglar-proof doors/windows", search.isHasSafetyDoors(),
                "Intercom", search.isHasIntercom(),
                "Security/CCTV", search.isHasCCTV(),
                "Alarm", search.isHasAlarm(),
                "Gated Community", search.isGated()
        );

        Map<String, Boolean> media = Map.of(
                "Internet", search.isHasInternet(),
                "TV", search.isHasTVMedia()
        );


        Map<String, Boolean> additionalSpace = Map.of(
                "Balcony", search.isHasBalcony(),
                "Terrace", search.isHasTerrace(),
                "Garden", search.isHasGarden(),
                "Parking", search.isHasParking(),
                "Storage Room", search.isHasStorageRoom(),
                "Basement", search.isHasBasement()
        );


        List<SearchHistoryDto> searchHistoryDtos = history.stream()
                .map(this::mapShToDto)
                .toList();

        return new OneSearchDto(
                search.getId(),
                search.getActive(),
                search.getLocation(),
                search.getLatitude(),
                search.getLongitude(),
                search.getArea(),
                search.getNumberOfRooms(),
                search.getFloor(),
                search.getBuildingType(),
                search.getYear(),
                search.getCondition(),
                search.getMarketType(),
                price,
                trend,
                priceTrend,
                equipment,
                safety,
                media,
                additionalSpace,
                searchHistoryDtos
        );
    }

    private SearchHistoryDto mapShToDto(SearchHistory sh){
        return new SearchHistoryDto(sh.getPrice(), sh.getCreatedAt());
    }


    public double getPriceTrend(List<SearchHistory> history) {
        if (history == null || history.size() < 2) return 0;

        history.sort(Comparator.comparing(SearchHistory::getCreatedAt));

        double previous = history.get(history.size() - 2).getPrice();
        double latest = history.get(history.size() - 1).getPrice();

        if (previous == 0) return 0;

        return ((latest - previous) / previous) * 100.0;
    }

    public static ApartmentsQueryDto fromSearchDto(SearchDto dto) {
        return new ApartmentsQueryDto(
                dto.area(),
                (int)dto.numberOfRooms(),
                (double) dto.rent(),
                dto.year(),
                dto.floor(),
                dto.maxFloor(),
                dto.heating(),
                dto.condition(),
                dto.marketType(),
                dto.buildingType(),

                // equipment
                boolToInt(dto.equipment().get("lodówka_bool")),
                boolToInt(dto.equipment().get("klimatyzacja_bool")),
                boolToInt(dto.equipment().get("winda_bool")),
                boolToInt(dto.equipment().get("kuchenka_bool")),
                boolToInt(dto.equipment().get("pralka_bool")),
                boolToInt(dto.equipment().get("zmywarka_bool")),
                boolToInt(dto.equipment().get("telewizor_bool")),
                boolToInt(dto.equipment().get("meble_bool")),
                boolToInt(dto.equipment().get("piekarnik_bool")),

                // safety
                boolToInt(dto.safety().get("domofon / wideofon_bool")),
                boolToInt(dto.safety().get("rolety antywłamaniowe_bool")),
                boolToInt(dto.safety().get("monitoring / ochrona_bool")),
                boolToInt(dto.safety().get("system alarmowy_bool")),
                boolToInt(dto.safety().get("drzwi / okna antywłamaniowe_bool")),
                boolToInt(dto.safety().get("teren zamknięty_bool")),

                // media
                boolToInt(dto.media().get("telewizja kablowa_bool")),
                boolToInt(dto.media().get("internet_bool")),

                // additionalSpace
                boolToInt(dto.additionalSpace().get("garaż/miejsce parkingowe_bool")),
                boolToInt(dto.additionalSpace().get("ogródek_bool")),
                boolToInt(dto.additionalSpace().get("taras_bool")),
                boolToInt(dto.additionalSpace().get("balkon_bool")),
                boolToInt(dto.additionalSpace().get("pom. użytkowe_bool")),
                boolToInt(dto.additionalSpace().get("piwnica_bool"))
                );
    }

    private static Integer boolToInt(Boolean b) {
        return (b != null && b) ? 1 : 0;
    }

}
