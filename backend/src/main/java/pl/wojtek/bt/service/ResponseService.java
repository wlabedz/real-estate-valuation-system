package pl.wojtek.bt.service;


import com.github.dockerjava.api.exception.UnauthorizedException;
import jakarta.mail.MessagingException;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpHeaders;
import org.springframework.stereotype.Service;
import pl.wojtek.bt.dto.QuestionDto;
import pl.wojtek.bt.dto.ResponseDto;
import pl.wojtek.bt.dto.UserDto;
import pl.wojtek.bt.exceptions.InvalidToken;
import pl.wojtek.bt.exceptions.UserNotFoundException;
import pl.wojtek.bt.model.Question;
import pl.wojtek.bt.model.Response;
import pl.wojtek.bt.model.UserEntity;
import pl.wojtek.bt.repository.QuestionRepository;
import pl.wojtek.bt.repository.ResponseRepository;
import pl.wojtek.bt.repository.UserRepository;
import pl.wojtek.bt.security.JWTGenerator;

import java.time.LocalDateTime;
import java.util.Optional;
import java.util.UUID;

@Service
public class ResponseService {

    private final ResponseRepository responseRepository;
    private final UserRepository userRepository;
    private final JWTGenerator jwtGenerator;
    private final QuestionRepository questionRepository;
    private final EmailService emailService;

    @Autowired
    public ResponseService(ResponseRepository responseRepository, QuestionRepository questionRepository, UserRepository userRepository, JWTGenerator jwtGenerator, EmailService mailService){
        this.responseRepository = responseRepository;
        this.userRepository = userRepository;
        this.jwtGenerator = jwtGenerator;
        this.questionRepository = questionRepository;
        this.emailService = mailService;
    }

    public void updateOrAddResponse(ResponseDto responseDto, HttpServletRequest request) throws InvalidToken, MessagingException {
        UserEntity submittingUser = getUserFromToken(request);

        boolean isAdmin = submittingUser.getRoles().stream()
                .anyMatch(role -> "ADMIN".equals(role.getName()));

        if(!isAdmin){
            throw new UnauthorizedException("You are not allowed to enter this page");
        }

        Response response = responseRepository.findByQuestion(responseDto.question()).orElse(null);

        if(response == null){
            response = new Response(responseDto.question(), submittingUser.getId(), responseDto.message());

            Optional<Question> questionOpt = questionRepository.findById(responseDto.question());

            questionOpt.ifPresent(q -> {
                q.setStatus("Responded");
                questionRepository.save(q);

                try {
                    emailService.sendResponseMail(
                            "wojciech.labedz2@gmail.com",
                            "Nestimate - response to your question",
                            responseDto.message(),
                            q.getMessage()
                    );
                } catch (MessagingException e) {
                    throw new RuntimeException(e);
                }
            });
        }else{
            response.setMessage(responseDto.message());
            response.setCreatedAt(LocalDateTime.now());
        }

        responseRepository.save(response);
    }

    public Optional<Response> getResponseByQuestionId(UUID id, HttpServletRequest request) throws InvalidToken {
        UserEntity submittingUser = getUserFromToken(request);

        boolean isAdmin = submittingUser.getRoles().stream()
                .anyMatch(role -> "ADMIN".equals(role.getName()));

        if(!isAdmin){
            throw new UnauthorizedException("You are not allowed to enter this page");
        }
        return responseRepository.findByQuestion(id);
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

}
