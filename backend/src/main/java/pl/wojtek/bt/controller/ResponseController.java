package pl.wojtek.bt.controller;

import jakarta.mail.MessagingException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import pl.wojtek.bt.dto.QuestionDto;
import pl.wojtek.bt.dto.QuestionsGetDto;
import pl.wojtek.bt.dto.QuestionsResponseDto;
import pl.wojtek.bt.dto.ResponseDto;
import pl.wojtek.bt.exceptions.InvalidToken;
import pl.wojtek.bt.service.QuestionService;
import pl.wojtek.bt.service.ResponseService;

import java.util.List;

@RestController
@RequestMapping("/api")
public class ResponseController {

    private final ResponseService responseService;

    @Autowired
    public ResponseController(ResponseService responseService) {
        this.responseService = responseService;
    }

    @PostMapping("/response")
    public ResponseEntity<String> respond(@RequestBody @Valid ResponseDto response, HttpServletRequest request) throws InvalidToken, MessagingException {
        responseService.updateOrAddResponse(response,request);
        return ResponseEntity
                .status(HttpStatus.CREATED)
                .body("Successfully submitted response");
    }

}
