package pl.wojtek.bt.service;


import com.github.dockerjava.api.exception.UnauthorizedException;
import jakarta.servlet.http.HttpServletRequest;
import org.apache.catalina.User;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpHeaders;
import org.springframework.stereotype.Service;
import pl.wojtek.bt.dto.*;
import pl.wojtek.bt.exceptions.*;
import pl.wojtek.bt.model.Question;
import pl.wojtek.bt.model.Response;
import pl.wojtek.bt.model.UserEntity;
import pl.wojtek.bt.model.UserPhoto;
import pl.wojtek.bt.repository.QuestionRepository;
import pl.wojtek.bt.repository.ResponseRepository;
import pl.wojtek.bt.repository.UserRepository;
import pl.wojtek.bt.security.JWTGenerator;

import java.time.LocalDateTime;
import java.util.Collections;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Service
public class QuestionService {

    private final QuestionRepository questionRepository;
    private final UserRepository userRepository;
    private final JWTGenerator jwtGenerator;
    private final ResponseRepository responseRepository;
    private final EmailService mailService;

    @Autowired
    public QuestionService(QuestionRepository questionRepository, UserRepository userRepository, JWTGenerator jwtGenerator, ResponseRepository responseRepository, EmailService mailService){
        this.questionRepository = questionRepository;
        this.userRepository = userRepository;
        this.jwtGenerator = jwtGenerator;
        this.responseRepository = responseRepository;
        this.mailService = mailService;
    }

    public void addQuestion(QuestionDto questionDto){
        Question q = new Question(questionDto.mail(),questionDto.message());
        questionRepository.save(q);
    }

    public List<QuestionsResponseDto> getAllQuestions(QuestionsGetDto questionsGetDto, HttpServletRequest request) throws InvalidToken {
        UserEntity submittingUser = getUserFromToken(request);

        boolean isAdmin = submittingUser.getRoles().stream()
                .anyMatch(role -> "ADMIN".equals(role.getName()));

        if(!isAdmin){
            throw new UnauthorizedException("You are not allowed to enter this page");
        }

        List<Question> questions = questionRepository.findAll();

        if (questionsGetDto.answered()) {
            questions = questions.stream()
                    .filter(q -> "Responded".equals(q.getStatus()))
                    .toList();
        }else{
            questions = questions.stream()
                    .filter(q -> "Submitted".equals(q.getStatus()))
                    .toList();
        }

        return questions.stream().map(this::mapToDto).toList();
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


    private QuestionsResponseDto mapToDto(Question question) {
        Optional<Response> response = responseRepository.findByQuestion(question.getId());

        String resp_message = null;
        LocalDateTime respondedAt = null;
        String respondent = null;

        if(response.isPresent()){
            resp_message = response.get().getMessage();
            respondedAt = response.get().getCreatedAt();
            UserEntity uss = userRepository.findById(response.get().getSubmitting()).orElse(null);

            if(uss != null){
                respondent = uss.getUsername();
            }
        }

        return new QuestionsResponseDto(question.getId(), question.getCreatedAt(),question.getStatus(),question.getMessage(),question.getMail(),resp_message,respondent,respondedAt);
    }
}
