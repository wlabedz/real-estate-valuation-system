package pl.wojtek.bt.dto;

import lombok.Getter;
import lombok.Setter;

@Getter
@Setter
public class AuthResponseDto {
    private String accessToken;
    private String tokenType = "Bearer: ";
    private String username;
    private String photo_url;

    public AuthResponseDto(String accessToken, String username, String photo_url){
        this.accessToken = accessToken;
        this.username = username;
        this.photo_url = photo_url;
    }
}

