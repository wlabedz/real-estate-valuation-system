package pl.wojtek.bt.repository;

import org.springframework.data.mongodb.repository.MongoRepository;
import pl.wojtek.bt.model.Roles;

import java.util.Optional;
import java.util.UUID;

public interface RoleRepository extends MongoRepository<Roles,UUID> {

    Optional<Roles> findByName(String name);

    int deleteByName(String name);

}
