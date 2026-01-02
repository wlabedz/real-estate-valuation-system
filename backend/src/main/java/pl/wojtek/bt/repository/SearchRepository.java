package pl.wojtek.bt.repository;

import org.springframework.data.mongodb.repository.MongoRepository;
import pl.wojtek.bt.model.Search;

import java.util.List;
import java.util.UUID;

public interface SearchRepository extends MongoRepository<Search,UUID> {
    List<Search> findAllByUser(UUID id);
    List<Search> findAllByUserAndActive(UUID user, int active);
}

