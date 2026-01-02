package pl.wojtek.bt.controller;

import jakarta.servlet.http.HttpServletRequest;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import pl.wojtek.bt.exceptions.FailedUploadingPhoto;
import pl.wojtek.bt.exceptions.InvalidToken;
import pl.wojtek.bt.exceptions.UserNotFoundException;
import pl.wojtek.bt.model.UserPhoto;
import pl.wojtek.bt.service.UserPhotoService;

@RestController
@RequestMapping("/api")
public class UserPhotoController {

    private final UserPhotoService userPhotoService;

    @Autowired
    public UserPhotoController(UserPhotoService userPhotoService){
        this.userPhotoService = userPhotoService;
    }


    @PostMapping("/userphotos")
    public ResponseEntity<UserPhoto> addPhoto(@RequestParam("photo") MultipartFile photo, HttpServletRequest request){
        UserPhoto photoUser;
        try{
            photoUser = userPhotoService.addPhoto(photo,request);
        }catch(InvalidToken exception){
            return new ResponseEntity<>(HttpStatus.UNAUTHORIZED);
        }catch (FailedUploadingPhoto exception) {
            return new ResponseEntity<>(HttpStatus.UNSUPPORTED_MEDIA_TYPE);
        }catch (UserNotFoundException exception){
            return new ResponseEntity<>(HttpStatus.BAD_REQUEST);
        }
        return new ResponseEntity<>(photoUser, HttpStatus.CREATED);
    }

    @DeleteMapping("/userphotos")
    public ResponseEntity<String> deleteUserPhoto(HttpServletRequest request) {
        try{
            userPhotoService.deletePhoto(request);
        }catch(InvalidToken exception){
            return new ResponseEntity<>(HttpStatus.UNAUTHORIZED);
        }catch (UserNotFoundException exception){
            return new ResponseEntity<>(HttpStatus.BAD_REQUEST);
        }
        return new ResponseEntity<>(HttpStatus.OK);
    }

}
