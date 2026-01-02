package pl.wojtek.bt.repository;

import org.springframework.data.mongodb.repository.MongoRepository;
import pl.wojtek.bt.model.SearchHistory;

import java.util.List;
import java.util.UUID;

public interface SearchHistoryRepository extends MongoRepository<SearchHistory,UUID> {
    List<SearchHistory> findAllBySearch(UUID search);

}
