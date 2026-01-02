package pl.wojtek.bt.controller;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import pl.wojtek.bt.dto.SearchDto;
import pl.wojtek.bt.dto.SearchQueryDto;
import pl.wojtek.bt.dto.SearchResponseDto;
import pl.wojtek.bt.dto.SearchesDto;
import pl.wojtek.bt.exceptions.FailedUploadingPhoto;
import pl.wojtek.bt.exceptions.InvalidToken;
import pl.wojtek.bt.exceptions.SearchNotFoundException;
import pl.wojtek.bt.exceptions.UserNotFoundException;
import pl.wojtek.bt.model.Search;
import pl.wojtek.bt.model.SearchHistory;
import pl.wojtek.bt.service.SearchService;

import java.util.Map;
import java.util.UUID;

@RestController
@RequestMapping("/api")
public class SearchController {

    private final SearchService searchService;

    @Autowired
    public SearchController(SearchService searchService) {
        this.searchService = searchService;
    }

    @PostMapping("/search")
    public ResponseEntity<SearchResponseDto> search(@RequestBody @Valid SearchDto searchDto, HttpServletRequest request){

        String token = request.getHeader(HttpHeaders.AUTHORIZATION);

        if(token == null || token.isEmpty()){
            Map<String, String> plots = searchService.getPlots(searchDto);

            String waterfallPlot = plots.get("waterfall_plot");
            String barPlot = plots.get("bar_plot");
            SearchResponseDto searchResponseDto = new SearchResponseDto(searchService.getSearchPrice(searchDto), barPlot, waterfallPlot);
            return ResponseEntity
                    .ok(searchResponseDto);
        }

        try{
            Map<String, String> plots = searchService.getPlots(searchDto);

            String waterfallPlot = plots.get("waterfall_plot");
            String barPlot = plots.get("bar_plot");

            SearchHistory searchHistory = searchService.addSearch(searchDto,request);
            SearchResponseDto searchResponseDto = new SearchResponseDto(searchHistory.getPrice(), barPlot, waterfallPlot);
            return ResponseEntity
                    .status(HttpStatus.CREATED)
                    .body(searchResponseDto);
        }catch(InvalidToken | UserNotFoundException exception){
            return new ResponseEntity<>(HttpStatus.UNAUTHORIZED);
        }
    }

    @PostMapping("/searches")
    public ResponseEntity<SearchesDto> yourSearches(@RequestBody @Valid SearchQueryDto searchQueryDto, HttpServletRequest request) throws InvalidToken {
        return ResponseEntity.ok(searchService.getAllUsersSearches(searchQueryDto, request));
    }

    @PutMapping("/searches/archive/{id}")
    public ResponseEntity<SearchesDto> archiveAndGet(@PathVariable UUID id, HttpServletRequest request) throws InvalidToken, SearchNotFoundException {
        return ResponseEntity.ok(searchService.archive(id, request));
    }


    @PutMapping("/searches/unarchive/{id}")
    public ResponseEntity<SearchesDto> unarchiveAndGet(@PathVariable UUID id, HttpServletRequest request) throws InvalidToken, SearchNotFoundException {
        return ResponseEntity.ok(searchService.unarchive(id, request));
    }

    @GetMapping("/searches/request/{id}")
    public ResponseEntity<SearchesDto> requestNewPricing(@PathVariable UUID id, HttpServletRequest request) throws InvalidToken, SearchNotFoundException {
        return ResponseEntity.ok(searchService.request(id, request));
    }


}
