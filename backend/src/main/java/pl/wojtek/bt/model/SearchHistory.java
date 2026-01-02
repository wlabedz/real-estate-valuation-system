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

@Document("search_history")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class SearchHistory {

    @Id
    private UUID id;

    private UUID search;

    private double price;

    private LocalDateTime createdAt;

    public SearchHistory(UUID search, double price){
        this.id = UUID.randomUUID();
        this.search = search;
        this.price = price;
        this.createdAt = LocalDateTime.now();
    }
}
