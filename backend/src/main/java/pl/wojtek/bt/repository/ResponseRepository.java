package pl.wojtek.bt.repository;

import org.springframework.data.mongodb.repository.MongoRepository;
import pl.wojtek.bt.model.Question;
import pl.wojtek.bt.model.Response;
import pl.wojtek.bt.model.Search;

import java.util.List;
import java.util.Optional;
import java.util.UUID;

public interface ResponseRepository extends MongoRepository<Response,UUID> {

    Optional<Response> findByQuestion(UUID question);
}
