package pl.wojtek.bt.dto;
import com.fasterxml.jackson.annotation.JsonProperty;


public record ApartmentsQueryDto(

    Double area,
    int rooms,
    Double rent,
    int year,
    int floor_pk,
    int floor_max,
    String heating,
    String condition,
    String market,
    String building,

    @JsonProperty("lodówka_bool")
    Integer lodowkaBool,

    @JsonProperty("klimatyzacja_bool")
    Integer klimatyzacjaBool,

    @JsonProperty("winda_bool")
    Integer windaBool,

    @JsonProperty("kuchenka_bool")
    Integer kuchenkaBool,

    @JsonProperty("pralka_bool")
    Integer pralkaBool,

    @JsonProperty("zmywarka_bool")
    Integer zmywarkaBool,

    @JsonProperty("telewizor_bool")
    Integer telewizorBool,

    @JsonProperty("meble_bool")
    Integer mebleBool,

    @JsonProperty("piekarnik_bool")
    Integer piekarnikBool,

    // safety
    @JsonProperty("domofon / wideofon_bool")
    Integer domofonWideofonBool,

    @JsonProperty("rolety antywłamaniowe_bool")
    Integer roletyAntywlamanioweBool,

    @JsonProperty("monitoring / ochrona_bool")
    Integer monitoringOchronaBool,

    @JsonProperty("system alarmowy_bool")
    Integer systemAlarmowyBool,

    @JsonProperty("drzwi / okna antywłamaniowe_bool")
    Integer drzwiOknaAntywlamanioweBool,

    @JsonProperty("teren zamknięty_bool")
    Integer terenZamknietyBool,

    // media
    @JsonProperty("telewizja kablowa_bool")
    Integer telewizjaKablowaBool,

    @JsonProperty("internet_bool")
    Integer internetBool,

    // additionalSpace
    @JsonProperty("garaż/miejsce parkingowe_bool")
    Integer garazMiejsceParkingoweBool,

    @JsonProperty("ogródek_bool")
    Integer ogrodekBool,

    @JsonProperty("taras_bool")
    Integer tarasBool,

    @JsonProperty("balkon_bool")
    Integer balkonBool,

    @JsonProperty("pom. użytkowe_bool")
    Integer pomUzytkoweBool,

    @JsonProperty("piwnica_bool")
    Integer piwnicaBool
){}
