package pl.wojtek.bt.service;

import org.springframework.web.multipart.MultipartFile;
import pl.wojtek.bt.CloudinaryUploadResult;

public interface CloudinaryService {
    CloudinaryUploadResult uploadFile(MultipartFile file, String folderName);

    String deleteFile(String public_id);
}
