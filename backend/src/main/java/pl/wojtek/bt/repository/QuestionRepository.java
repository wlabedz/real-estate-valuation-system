package pl.wojtek.bt.repository;

import org.springframework.data.mongodb.repository.MongoRepository;
import pl.wojtek.bt.model.Question;

import java.util.Optional;
import java.util.UUID;

public interface QuestionRepository extends MongoRepository<Question,UUID> {

}
