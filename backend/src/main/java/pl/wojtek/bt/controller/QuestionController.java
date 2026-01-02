package pl.wojtek.bt.controller;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import pl.wojtek.bt.dto.QuestionDto;
import pl.wojtek.bt.dto.QuestionsGetDto;
import pl.wojtek.bt.dto.QuestionsResponseDto;
import pl.wojtek.bt.exceptions.InvalidToken;
import pl.wojtek.bt.service.QuestionService;

import java.util.List;

@RestController
@RequestMapping("/api")
public class QuestionController {

    private final QuestionService questionService;

    @Autowired
    public QuestionController(QuestionService questionService) {
        this.questionService = questionService;
    }

    @PostMapping("/questions")
    public ResponseEntity<String> getUser(@RequestBody @Valid QuestionDto question){
        questionService.addQuestion(question);
        return ResponseEntity
                .status(HttpStatus.CREATED)
                .body("Successfully submitted question");
    }

    @PostMapping("/questions/get")
    public ResponseEntity<List<QuestionsResponseDto>> getQuestions(@RequestBody @Valid QuestionsGetDto questionsGetDto, HttpServletRequest request) throws InvalidToken {
        return ResponseEntity.ok(questionService.getAllQuestions(questionsGetDto, request));
    }



}
