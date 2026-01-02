package pl.wojtek.bt.model;

import jakarta.persistence.Id;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.springframework.data.mongodb.core.mapping.Document;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

@Document("users")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class UserEntity {

    @Id
    private UUID id;

    private String name;

    private String surname;

    private String username;

    private String mail;

    private String password;

    private UUID photo;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;

    private List<Roles> roles = new ArrayList<>();

    private String activationToken;

    private LocalDateTime activationTokenExpiry;

    private Boolean active;

    private String resetPasswordToken;

    private LocalDateTime resetPasswordTokenExpiry;

    public UserEntity(String name, String surname, String mail, String username, String password, String activationToken){
        this.id = UUID.randomUUID();
        this.name = name;
        this.surname = surname;
        this.mail = mail;
        this.username = username;
        this.password = password;
        this.photo = null;
        this.createdAt = LocalDateTime.now();
        this.updatedAt = null;
        this.activationToken = activationToken;
        this.activationTokenExpiry = LocalDateTime.now().plusMinutes(10);
        this.active = false;
        this.resetPasswordToken = null;
        this.resetPasswordTokenExpiry = null;
    }
}
