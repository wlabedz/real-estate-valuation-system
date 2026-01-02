package pl.wojtek.bt.controller;

import jakarta.mail.MessagingException;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.web.bind.annotation.*;
import pl.wojtek.bt.dto.*;
import pl.wojtek.bt.exceptions.*;
import pl.wojtek.bt.service.UserService;

@RestController
@RequestMapping("/api/auth")
public class AuthController {

    private final UserService userService;

    @Autowired
    public AuthController(UserService userService){
        this.userService = userService;
    }

    @PostMapping("login")
    public ResponseEntity<AuthResponseDto> login(@RequestBody @Valid LoginDto loginDto) throws InactiveAccountException {
        AuthResponseDto authResponseDto = userService.login(loginDto);
        return new ResponseEntity<>(authResponseDto, HttpStatus.OK);
    }

    @PostMapping("register")
    public ResponseEntity<String> register(@RequestBody @Valid RegisterDto registerDto) throws EmailTakenException, UsernameTakenException, MessagingException {
        userService.registerUser(registerDto);
        return new ResponseEntity<>("The account has been created", HttpStatus.OK);
    }

    @PostMapping("/activate")
    public ResponseEntity<AuthResponseDto> activate(@RequestBody @Valid ActivateDto activateDto) throws InvalidToken {
        return ResponseEntity.ok(userService.activate(activateDto));
    }

    @PostMapping("/reset")
    public ResponseEntity<String> resetPassword(@RequestBody @Valid ResetDto resetDto) throws InvalidToken {
        userService.resetPassword(resetDto);
        return ResponseEntity.ok("Password successfully reset");
    }

    @PostMapping("/forgot-password")
    public ResponseEntity<String> forgotPassword(@RequestBody @Valid ForgotDto forgotDto) throws InvalidToken, MessagingException {
        userService.forgotPassword(forgotDto);
        return ResponseEntity.ok("Password reset link has been sent to your mailbox");
    }

    @GetMapping("activate")
    public ResponseEntity<?> getActivationPage() {
        return ResponseEntity.ok().build();
    }


    @PostMapping("/change-password")
    public ResponseEntity<String> changePassword(@RequestHeader("Authorization") String token,
                                             @RequestBody ChangePasswordDto changePasswordDto) {
        try{
            userService.changePassword(changePasswordDto,token);
            return ResponseEntity.ok("Password successfully changed");
        }catch(InvalidToken | InvalidCredentialsException | UsernameNotFoundException exception){
            return new ResponseEntity<>(exception.getMessage(), HttpStatus.UNAUTHORIZED);
        }
    }

}

