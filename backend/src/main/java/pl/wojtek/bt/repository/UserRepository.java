package pl.wojtek.bt.repository;

import org.springframework.data.mongodb.repository.MongoRepository;
import pl.wojtek.bt.model.UserEntity;

import java.util.Optional;
import java.util.UUID;

public interface UserRepository extends MongoRepository<UserEntity, UUID> {

    Optional<UserEntity> findByUsername(String username);
    Optional<UserEntity> findByMail(String email);
    Optional<UserEntity> findByActivationToken(String token);
    Optional<UserEntity> findByResetPasswordToken(String token);

    Boolean existsByUsername(String username);

    Boolean existsByMail(String mail);

    int deleteByUsername(String username);
}