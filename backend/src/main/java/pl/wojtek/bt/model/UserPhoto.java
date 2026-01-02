package pl.wojtek.bt.model;

import lombok.Getter;
import lombok.Setter;
import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;

import java.time.LocalDateTime;
import java.util.UUID;

@Getter
@Setter
@Document("photo")
public class UserPhoto {

    @Id
    private UUID id;

    private String link;

    private String public_id;

    private LocalDateTime uploadedAt;

    public UserPhoto(String link, String public_id){
        setId(UUID.randomUUID());
        setLink(link);
        setPublic_id(public_id);
        setUploadedAt(LocalDateTime.now());
    }
}
