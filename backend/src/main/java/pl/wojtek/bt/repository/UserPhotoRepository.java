package pl.wojtek.bt.repository;

import org.springframework.data.mongodb.repository.MongoRepository;
import pl.wojtek.bt.model.UserPhoto;

import java.util.UUID;

public interface UserPhotoRepository extends MongoRepository<UserPhoto, UUID> {
}
