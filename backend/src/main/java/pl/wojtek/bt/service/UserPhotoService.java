package pl.wojtek.bt.service;


import jakarta.servlet.http.HttpServletRequest;
import org.apache.catalina.User;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.core.io.InputStreamResource;
import org.springframework.core.io.Resource;
import org.springframework.http.HttpHeaders;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;
import pl.wojtek.bt.CloudinaryUploadResult;
import pl.wojtek.bt.exceptions.FailedUploadingPhoto;
import pl.wojtek.bt.exceptions.FileException;
import pl.wojtek.bt.exceptions.InvalidToken;
import pl.wojtek.bt.exceptions.UserNotFoundException;
import pl.wojtek.bt.model.UserEntity;
import pl.wojtek.bt.model.UserPhoto;
import pl.wojtek.bt.repository.UserPhotoRepository;
import pl.wojtek.bt.repository.UserRepository;
import pl.wojtek.bt.security.JWTGenerator;

import java.io.InputStream;
import java.time.LocalDateTime;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;

@Service
public class UserPhotoService {

    @Autowired
    private final CloudinaryService cloudinaryService;

    private final UserPhotoRepository photoUserRepository;
    private final JWTGenerator jwtGenerator;
    private final UserRepository userRepository;

    @Autowired
    public UserPhotoService(CloudinaryService cloudinaryService, UserPhotoRepository userPhotoRepository, JWTGenerator jwtGenerator,
                            UserRepository userRepository) {
        this.cloudinaryService = cloudinaryService;
        this.photoUserRepository = userPhotoRepository;
        this.jwtGenerator = jwtGenerator;
        this.userRepository = userRepository;
    }


    public UserPhoto addPhoto(MultipartFile content, HttpServletRequest request) throws InvalidToken, FailedUploadingPhoto {
        if(!Objects.equals(content.getContentType(), "image/png") && !Objects.equals(content.getContentType(), "image/jpeg") && !Objects.equals(content.getContentType(), "image/gif")){
            throw new FailedUploadingPhoto("Unsupported file format");
        }

        UserEntity user = getUserFromToken(request);
        CloudinaryUploadResult result;
        String link;
        String public_id;
        try {
            result = cloudinaryService.uploadFile(content, "user-pictures");
            link = result.getSecureUrl();
            public_id = result.getPublicId();

        }catch(FileException e){
            throw new FailedUploadingPhoto(e.getMessage());
        }

        UserPhoto usph = new UserPhoto(link, public_id);

        UUID toDelete = user.getPhoto();
        if(toDelete != null){
            photoUserRepository.deleteById(toDelete);
        }
        user.setPhoto(usph.getId());

        userRepository.save(user);

        return photoUserRepository.save(usph);
    }


    public Optional<UserPhoto> getPhotoById(UUID id){
        if(id == null){
            return Optional.empty();
        }
        return photoUserRepository.findById(id);
    }


    public void deletePhoto(HttpServletRequest request) throws InvalidToken, UserNotFoundException {
        UserEntity user = getUserFromToken(request);
        UserPhoto photo = getPhotoById(user.getPhoto()).orElse(null);

        user.setPhoto(null);
        user.setUpdatedAt(LocalDateTime.now());
        userRepository.save(user);

        if(photo != null){
            deletePhotoFromBoth(photo);
        }
    }


    public void deletePhotoFromBoth(UserPhoto photo){
        photoUserRepository.deleteById(photo.getId());
    }


    private UserEntity getUserFromToken(HttpServletRequest request) throws InvalidToken {
        String token = request.getHeader(HttpHeaders.AUTHORIZATION);

        if (token != null && token.startsWith("Bearer ")) {
            token = token.substring(7);
        } else {
            throw new InvalidToken("Token body does not comply with assumed format and therefore cannot be validated");
        }

        String username = jwtGenerator.getUsernameFromJWT(token);
        UserEntity user;

        user = userRepository.findByUsername(username).orElse(null);
        if(user == null){
            throw new UserNotFoundException("User could not have been found.");
        }

        return user;
    }

    public void deletePhotoById(UUID id){
        UserPhoto photo = getPhotoById(id).orElse(null);
        if(photo != null){
            deletePhotoFromBoth(photo);
        }
    }

}
