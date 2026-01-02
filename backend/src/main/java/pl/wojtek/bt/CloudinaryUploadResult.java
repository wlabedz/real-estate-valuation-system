package pl.wojtek.bt;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.Getter;
import lombok.Setter;

@Data
@AllArgsConstructor
@Getter
@Setter
public class CloudinaryUploadResult {
    private String secureUrl;
    private String publicId;

}