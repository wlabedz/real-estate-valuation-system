package pl.wojtek.bt.service;


import com.github.dockerjava.api.exception.UnauthorizedException;
import jakarta.mail.MessagingException;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.core.io.Resource;
import org.springframework.http.HttpHeaders;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import pl.wojtek.bt.dto.*;
import pl.wojtek.bt.exceptions.*;
import pl.wojtek.bt.model.Roles;
import pl.wojtek.bt.model.UserEntity;
import pl.wojtek.bt.model.UserPhoto;
import pl.wojtek.bt.repository.RoleRepository;
import pl.wojtek.bt.repository.UserRepository;
import pl.wojtek.bt.security.JWTGenerator;

import java.time.LocalDateTime;
import java.util.*;
import java.util.stream.Collectors;

@Service
public class UserService {

    private final UserRepository userRepository;
    private final JWTGenerator jwtGenerator;
    private final UserPhotoService userPhotoService;
    private final PasswordEncoder passwordEncoder;
    private final RoleRepository roleRepository;
    private final AuthenticationManager authenticationManager;
    private final EmailService mailService;

    @Autowired
    public UserService(UserRepository userRepository, UserPhotoService userPhotoService,
                       JWTGenerator jwtGenerator, PasswordEncoder passwordEncoder,
                       RoleRepository roleRepository, AuthenticationManager authenticationManager,
                       EmailService mailService){
        this.userRepository = userRepository;
        this.jwtGenerator = jwtGenerator;
        this.userPhotoService = userPhotoService;
        this.passwordEncoder = passwordEncoder;
        this.roleRepository = roleRepository;
        this.authenticationManager = authenticationManager;
        this.mailService = mailService;
    }

    public UserEntity getUserByUsername(String username){
        return userRepository.findAll()
                .stream()
                .filter(userEntity -> userEntity.getUsername().equals(username))
                .findFirst().orElseThrow(() -> new UserNotFoundException(username));
    }

    public UserDto getUserByRequest(HttpServletRequest request) throws FileException, UserNotFoundException, InvalidToken {
        UserEntity user = getUserFromToken(request);

        UserPhoto usph = null;

        if(user.getPhoto() != null){
            usph = userPhotoService.getPhotoById(user.getPhoto()).orElse(null);
        }

        String content;
        if(usph != null){
            try{
                content = usph.getLink();
            }catch(Exception e){
                throw new FileException("Cannot load user picture",e);
            }
        }else{
            content = null;
        }

        return new UserDto(user.getUsername(), user.getName(), user.getSurname(), user.getMail(), content);
    }


    public List<UserLDto> getAll() {
        return userRepository.findAll().stream()
                .filter(user -> !user.getRoles().isEmpty())
                .map(this::mapToDtoL)
                .toList();
    }

    public UserDto patchUser(UserLPatchDto userPatchDto, HttpServletRequest request) throws InvalidToken {
        UserEntity userSubmitting = getUserFromToken(request);

        boolean isAdmin = userSubmitting.getRoles().stream()
                .anyMatch(role -> "ADMIN".equals(role.getName()));

        if(!isAdmin){
            throw new UnauthorizedException("You are not allowed to enter this page");
        }

        UserEntity user = getUserByUsername(userPatchDto.username());

        List<Roles> roles = new ArrayList<>();
        roles.add(new Roles(userPatchDto.role()));
        user.setRoles(roles);
        user.setSurname(userPatchDto.surname());
        user.setName(userPatchDto.name());

        if(userPatchDto.deletePhoto() != null && userPatchDto.deletePhoto()){
            if(user.getPhoto() != null) {
                UserPhoto uph = userPhotoService.getPhotoById(user.getPhoto()).orElse(null);
                if (uph != null) {
                    userPhotoService.deletePhotoFromBoth(uph);
                    user.setPhoto(null);
                }
            }
        }
        return mapToDto(userRepository.save(user));
    }

    public UserDto removeUserPhoto(String username, HttpServletRequest request) throws InvalidToken {
        UserEntity userSubmitting = getUserFromToken(request);

        boolean isAdmin = userSubmitting.getRoles().stream()
                .anyMatch(role -> "ADMIN".equals(role.getName()));

        if(!isAdmin){
            throw new UnauthorizedException("You are not allowed to enter this page");
        }

        UserEntity user = getUserByUsername(username);

        if(user.getPhoto() != null) {
            UserPhoto uph = userPhotoService.getPhotoById(user.getPhoto()).orElse(null);
            if (uph != null) {
                userPhotoService.deletePhotoFromBoth(uph);
                user.setPhoto(null);
            }
        }

        return mapToDto(userRepository.save(user));
    }




    public void removeByUsername(String username, HttpServletRequest request) throws InvalidToken {

        UserEntity userSubmitting = getUserFromToken(request);

        boolean isAdmin = userSubmitting.getRoles().stream()
                .anyMatch(role -> "ADMIN".equals(role.getName()));

        if(!isAdmin){
            throw new UnauthorizedException("You are not allowed to enter this page");
        }

        UserEntity userToDelete =
                userRepository.findAll()
                        .stream()
                        .filter(user -> user.getUsername().equals(username))
                        .findFirst().
                        orElseThrow(() -> new UserNotFoundException(username));
        if(userToDelete.getPhoto() != null){
            userPhotoService.deletePhotoById(userToDelete.getPhoto());
        }
        userRepository.deleteById(userToDelete.getId());
    }

    public void registerUser(RegisterDto registerDto) throws UsernameTakenException, EmailTakenException, MessagingException {
        if(userRepository.existsByUsername(registerDto.getUsername())){
            throw new UsernameTakenException(registerDto.getUsername());
        }

        if(userRepository.existsByMail(registerDto.getMail())){
            throw new EmailTakenException(registerDto.getMail());
        }

        String token = UUID.randomUUID().toString();

        UserEntity user = new UserEntity(registerDto.getName(), registerDto.getSurname(),
                registerDto.getMail(), registerDto.getUsername(),passwordEncoder.encode(registerDto.getPassword()),token);

        Roles roles;

        roles = roleRepository.findByName("USER").orElse(null);

        user.setRoles(Collections.singletonList(roles));
        String link = "http://localhost:5173/" + "activate?token=" + token;
        UserEntity p = userRepository.save(user);

        mailService.sendWelcomeEmail("wojciech.labedz2@gmail.com","Nestimate - your activation link", user.getName()+" "+user.getSurname(),link);
    }

    public AuthResponseDto activate(ActivateDto activateDto) throws InvalidToken {
        String token = activateDto.token();

        UserEntity user = userRepository.findByActivationToken(token)
                .orElseThrow(() -> new InvalidToken("Invalid activation token"));

        if (user.getActivationTokenExpiry() == null || user.getActivationTokenExpiry().isBefore(LocalDateTime.now())) {
            throw new InvalidToken("Activation token expired");
        }

        user.setActive(true);
        user.setActivationToken(null);
        user.setActivationTokenExpiry(null);

        userRepository.save(user);

        List<GrantedAuthority> authorities = user.getRoles().stream()
                .map(role -> new SimpleGrantedAuthority(role.getName()))
                .collect(Collectors.toList());

        Authentication authentication = new UsernamePasswordAuthenticationToken(
                user.getUsername(),
                null,
                authorities
        );

        SecurityContextHolder.getContext().setAuthentication(authentication);

        String authToken = jwtGenerator.generateToken(authentication);

        String username = user.getName() + " " + user.getSurname();

        return new AuthResponseDto(authToken, username, null);
    }

    public void resetPassword(ResetDto resetDto) throws InvalidToken {
        String token = resetDto.token();

        UserEntity user = userRepository.findByResetPasswordToken(token)
                .orElseThrow(() -> new InvalidToken("Invalid password reset token"));

        if (user.getResetPasswordTokenExpiry() == null || user.getResetPasswordTokenExpiry().isBefore(LocalDateTime.now())) {
            throw new InvalidToken("Password reset token expired");
        }

        user.setResetPasswordTokenExpiry(null);
        user.setResetPasswordToken(null);
        user.setPassword(passwordEncoder.encode(resetDto.newPassword()));

        userRepository.save(user);
    }

    public void forgotPassword(ForgotDto forgotDto) throws MessagingException {
        String token = UUID.randomUUID().toString();

        UserEntity user = userRepository.findByMail(forgotDto.mail()).orElse(null);

        if(user != null){
            String link = "http://localhost:5173/" + "reset?token=" + token;
            user.setResetPasswordToken(token);
            user.setResetPasswordTokenExpiry(LocalDateTime.now().plusMinutes(10));
            userRepository.save(user);

            mailService.sendResetEmail("wojciech.labedz2@gmail.com", "Nestimate - your password reset link", user.getName()+" "+user.getSurname(), link);

        }
    }

    public String changePassword(ChangePasswordDto changePasswordDto, String token) throws InvalidToken, UsernameNotFoundException, InvalidCredentialsException {
        String jwt = token.startsWith("Bearer ") ? token.substring(7) : token;
        if (!jwtGenerator.validateToken(jwt)) {
            throw new InvalidToken("Invalid or expired token");
        }

        String username = jwtGenerator.getUsernameFromJWT(jwt);

        UserEntity user = userRepository.findByUsername(username)
                .orElseThrow(() -> new UsernameNotFoundException("User not found"));

        if (!passwordEncoder.matches(changePasswordDto.oldPassword(), user.getPassword())) {
            throw new InvalidCredentialsException("Old password is incorrect");
        }

        String newPassword = passwordEncoder.encode(changePasswordDto.newPassword());
        user.setPassword(newPassword);
        userRepository.save(user);
        return newPassword;
    }

    public AuthResponseDto login(LoginDto loginDto) throws InactiveAccountException {
        UserEntity user = getUserByUsername(loginDto.username());

        if(!user.getActive()){
            throw new InactiveAccountException("The account has not been activated. Check your mailbox.");
        }

        Authentication authentication = authenticationManager.authenticate(
                new UsernamePasswordAuthenticationToken(loginDto.username(),
                        loginDto.password()));

        SecurityContextHolder.getContext().setAuthentication(authentication);
        String token = jwtGenerator.generateToken(authentication);

        String name = getUserByUsername(loginDto.username()).getName();
        String surname = getUserByUsername(loginDto.username()).getSurname();

        UUID photo_id = getUserByUsername(loginDto.username()).getPhoto();
        String photo_url = null;

        if(photo_id != null){
            UserPhoto uph = userPhotoService.getPhotoById(photo_id).orElse(null);

            if(uph != null){
                photo_url = uph.getLink();
            }
        }

        String username = name.concat(" ").concat(surname);

        return new AuthResponseDto(token, username, photo_url);
    }

    private UserDto mapToDto(UserEntity user) {
        UserPhoto userPhoto = null;
        if(user.getPhoto() != null){
            userPhoto = userPhotoService.getPhotoById(user.getPhoto()).orElse(null);
        }

        String content;
        if(userPhoto != null){
            try{
                content = userPhoto.getLink();
            }catch(Exception e){
                throw new FileException("Cannot load user picture",e);
            }
        }else{
            content = null;
        }
        return new UserDto(
                user.getUsername(),
                user.getName(),
                user.getSurname(),
                user.getMail(),
                content
        );
    }


    private UserLDto mapToDtoL(UserEntity user) {
        UserPhoto userPhoto = null;
        if(user.getPhoto() != null){
            userPhoto = userPhotoService.getPhotoById(user.getPhoto()).orElse(null);
        }

        String content;
        if(userPhoto != null){
            try{
                content = userPhoto.getLink();
            }catch(Exception e){
                throw new FileException("Cannot load user picture",e);
            }
        }else{
            content = null;
        }
        return new UserLDto(
                user.getUsername(),
                user.getName(),
                user.getSurname(),
                user.getMail(),
                user.getRoles().get(0).getName(),
                content
        );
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


    public void updateUser(UserPatchDto userPatchDto, HttpServletRequest request) throws InvalidToken {
        UserEntity user = getUserFromToken(request);

        user.setName(userPatchDto.name());
        user.setSurname(userPatchDto.surname());

        userRepository.save(user);
    }
}
