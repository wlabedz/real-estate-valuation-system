package pl.wojtek.bt.controller;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import okhttp3.Response;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import pl.wojtek.bt.dto.UserDto;
import pl.wojtek.bt.dto.UserLDto;
import pl.wojtek.bt.dto.UserLPatchDto;
import pl.wojtek.bt.dto.UserPatchDto;
import pl.wojtek.bt.exceptions.*;
import pl.wojtek.bt.service.UserService;

import java.util.List;

@RestController
@RequestMapping("/api")
public class UserController {

    private final UserService userService;

    @Autowired
    public UserController(UserService userService) {
        this.userService = userService;
    }

    @GetMapping("/user")
    public ResponseEntity<UserDto> getUser(HttpServletRequest request){
        UserDto user;
        try{
            user = userService.getUserByRequest(request);
        }catch(InvalidToken exception){
            return new ResponseEntity<>(HttpStatus.UNAUTHORIZED);
        }catch (UserNotFoundException exception) {
            return new ResponseEntity<>(HttpStatus.NOT_FOUND);
        }
        return ResponseEntity.ok(user);
    }


    @GetMapping("/users")
    public ResponseEntity<List<UserLDto>> getAllUsers() {
        List<UserLDto> users = userService.getAll();
        return ResponseEntity.ok(users);
    }


    @DeleteMapping("/users/{username}")
    public void deleteUserById(@PathVariable String username, HttpServletRequest request) throws InvalidToken {
        userService.removeByUsername(username, request);
    }

    @PatchMapping("/user")
    public ResponseEntity<String> updateUser(@RequestBody @Valid UserPatchDto userPatchDto, HttpServletRequest request) throws InvalidToken {
        userService.updateUser(userPatchDto, request);
        return ResponseEntity.ok("Successfully updated the user");
    }

    @DeleteMapping("/photo/{username}")
    public ResponseEntity<UserDto> removePhoto(@PathVariable String username, HttpServletRequest request) throws InvalidToken {
        return ResponseEntity.ok(userService.removeUserPhoto(username, request));
    }

    @PatchMapping("/admin/user")
    public ResponseEntity<List<UserLDto>> patchUser(@RequestBody @Valid UserLPatchDto userLPatchDto, HttpServletRequest request) throws InvalidToken {
        userService.patchUser(userLPatchDto,request);

        return ResponseEntity.ok(userService.getAll());
    }

}
