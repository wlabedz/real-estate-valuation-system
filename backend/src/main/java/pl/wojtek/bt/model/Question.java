package pl.wojtek.bt.model;


import jakarta.persistence.Id;
import lombok.Getter;
import lombok.Setter;
import org.springframework.data.mongodb.core.mapping.Document;

import java.time.LocalDateTime;
import java.util.UUID;

@Document("questions")
@Getter
@Setter
public class Question {

    @Id
    private UUID id;

    private String mail;

    private LocalDateTime createdAt;

    private String status;

    private String message;

    public Question(String mail, String message){
        this.id = UUID.randomUUID();
        this.mail = mail;
        this.message = message;
        this.status = "Submitted";
        this.createdAt = LocalDateTime.now();
    }
}
