package pl.wojtek.bt.model;


import jakarta.persistence.Id;
import lombok.Getter;
import lombok.Setter;
import org.springframework.data.mongodb.core.mapping.Document;

import java.time.LocalDateTime;
import java.util.UUID;

@Document("response")
@Getter
@Setter
public class Response {

    @Id
    private UUID id;

    private UUID question;

    private UUID submitting;

    private LocalDateTime createdAt;

    private String message;

    public Response(UUID question, UUID submitting, String message){
        this.id = UUID.randomUUID();
        this.submitting = submitting;
        this.question = question;
        this.message = message;
        this.createdAt = LocalDateTime.now();
    }
}
