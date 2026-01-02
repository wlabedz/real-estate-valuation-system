package pl.wojtek.bt.model;

import jakarta.persistence.Id;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.springframework.data.mongodb.core.mapping.Document;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Document("search")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Search {

    @Id
    private UUID id;

    private UUID user;

    private String location;

    private double latitude;
    private double longitude;

    private double area;

    private int numberOfRooms;

    private int floor;
    private int maxFloor;

    private int year;
    private int rent;

    private String buildingType;
    private String condition;
    private String marketType;
    private String heating;

    private boolean hasLift;
    private boolean isFurnished;
    private boolean hasAC;
    private boolean hasStove;
    private boolean hasOven;
    private boolean hasDishwasher;
    private boolean hasWashingMachine;
    private boolean hasTV;
    private boolean hasFridge;

    private boolean hasRollers;
    private boolean hasSafetyDoors;
    private boolean hasIntercom;
    private boolean hasCCTV;
    private boolean hasAlarm;
    private boolean isGated;

    private boolean hasInternet;
    private boolean hasTVMedia;

    private boolean hasBalcony;
    private boolean hasTerrace;
    private boolean hasGarden;
    private boolean hasParking;
    private boolean hasStorageRoom;
    private boolean hasBasement;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;

    private int active;

    public Search(UUID user, String location, double latitude, double longitude,
                  double area, int numberOfRooms, int floor, int maxFloor, int year, int rent, String buildingType,
                  String condition, String marketType, String heating, Map<String, Boolean> equipment, Map<String, Boolean> safety, Map<String, Boolean> media, Map<String, Boolean> additionalSpace){
        this.id = UUID.randomUUID();
        this.user = user;
        this.location = location;
        this.latitude = latitude;
        this.longitude = longitude;
        this.area = area;
        this.numberOfRooms = numberOfRooms;
        this.floor = floor;
        this.maxFloor = maxFloor;
        this.year = year;
        this.rent = rent;
        this.buildingType = buildingType;
        this.condition = condition;
        this.marketType = marketType;
        this.heating = heating;

        this.hasLift = equipment.get("winda_bool");
        this.isFurnished = equipment.get("meble_bool");
        this.hasAC = equipment.get("klimatyzacja_bool");
        this.hasStove = equipment.get("kuchenka_bool");
        this.hasOven = equipment.get("piekarnik_bool");
        this.hasDishwasher = equipment.get("zmywarka_bool");
        this.hasWashingMachine = equipment.get("pralka_bool");
        this.hasTV = equipment.get("telewizor_bool");
        this.hasFridge = equipment.get("lodówka_bool");

        this.hasRollers = safety.get("rolety antywłamaniowe_bool");
        this.hasSafetyDoors = safety.get("drzwi / okna antywłamaniowe_bool");
        this.hasIntercom = safety.get("domofon / wideofon_bool");
        this.hasCCTV = safety.get("monitoring / ochrona_bool");
        this.hasAlarm = safety.get("system alarmowy_bool");
        this.isGated = safety.get("teren zamknięty_bool");

        this.hasTVMedia = media.get("telewizja kablowa_bool");
        this.hasInternet = media.get("internet_bool");

        this.hasParking = additionalSpace.get("garaż/miejsce parkingowe_bool");
        this.hasGarden = additionalSpace.get("ogródek_bool");
        this.hasTerrace = additionalSpace.get("taras_bool");
        this.hasBalcony = additionalSpace.get("balkon_bool");
        this.hasStorageRoom = additionalSpace.get("pom. użytkowe_bool");
        this.hasBasement = additionalSpace.get("piwnica_bool");


        this.createdAt = LocalDateTime.now();
        this.updatedAt = LocalDateTime.now();
        this.active = 1;
    }
}
