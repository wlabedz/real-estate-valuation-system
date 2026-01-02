package pl.wojtek.bt.service;

import com.cloudinary.Cloudinary;
import jakarta.annotation.Resource;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;
import pl.wojtek.bt.CloudinaryUploadResult;
import pl.wojtek.bt.exceptions.FileException;

import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

@Service
public class CloudinaryServiceImpl implements CloudinaryService {

    @Resource
    private Cloudinary cloudinary;

    @Override
    public CloudinaryUploadResult uploadFile(MultipartFile file, String folderName) {
        try{
            HashMap<Object, Object> options = new HashMap<>();
            options.put("folder", folderName);
            Map uploadedFile = cloudinary.uploader().upload(file.getBytes(), options);

            String secureUrl = (String) uploadedFile.get("secure_url");
            String publicId = (String) uploadedFile.get("public_id");

            return new CloudinaryUploadResult(secureUrl, publicId);

        }catch (IOException e){
            throw new FileException("Failed uploading the picture.",e);
        }
    }

    @Override
    public String deleteFile(String publicId) {
        try {
            Map result = cloudinary.uploader().destroy(publicId, Map.of());
            return (String) result.get("result");
        } catch (IOException e) {
            throw new FileException("Failed deleting the picture.", e);
        }
    }
}