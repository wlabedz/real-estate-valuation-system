package pl.wojtek.bt.service;

import jakarta.mail.MessagingException;
import jakarta.mail.internet.MimeMessage;
import org.springframework.core.io.ClassPathResource;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.mail.javamail.MimeMessageHelper;
import org.springframework.stereotype.Service;
import org.thymeleaf.TemplateEngine;
import org.thymeleaf.context.Context;

import java.time.LocalDateTime;

@Service
public class EmailService {

    private final JavaMailSender mailSender;
    private final TemplateEngine templateEngine;

    public EmailService(JavaMailSender mailSender, TemplateEngine templateEngine) {
        this.mailSender = mailSender;
        this.templateEngine = templateEngine;
    }

    public void sendWelcomeEmail(String to, String subject, String name, String activationLink) throws MessagingException {
        MimeMessage message = mailSender.createMimeMessage();
        MimeMessageHelper helper = new MimeMessageHelper(message, true, "UTF-8");

        Context context = new Context();
        context.setVariable("name", name);
        context.setVariable("activationLink", activationLink);
        context.setVariable("year", LocalDateTime.now().getYear());

        String htmlContent = templateEngine.process("welcome_email.html", context);

        helper.setTo(to);
        helper.setSubject(subject);
        helper.setText(htmlContent, true);
        helper.addInline("logoImage", new ClassPathResource("images/logo_nestimate.png"), "image/png");
        helper.addInline("logoImageInv", new ClassPathResource("images/logo_nestimate_inv.png"), "image/png");


        mailSender.send(message);
    }

    public void sendResponseMail(String to, String subject, String content, String question) throws MessagingException {
        MimeMessage message = mailSender.createMimeMessage();
        MimeMessageHelper helper = new MimeMessageHelper(message, true, "UTF-8");

        Context context = new Context();
        context.setVariable("year", LocalDateTime.now().getYear());
        context.setVariable("content", content);
        context.setVariable("yourQuestion", question);

        String htmlContent = templateEngine.process("response_email.html", context);

        helper.setTo(to);
        helper.setSubject(subject);
        helper.setText(htmlContent, true);
        helper.addInline("logoImage", new ClassPathResource("images/logo_nestimate.png"), "image/png");
        helper.addInline("logoImageInv", new ClassPathResource("images/logo_nestimate_inv.png"), "image/png");

        mailSender.send(message);
    }

    public void sendResetEmail(String to, String subject, String name, String activationLink) throws MessagingException {
        MimeMessage message = mailSender.createMimeMessage();
        MimeMessageHelper helper = new MimeMessageHelper(message, true, "UTF-8");

        Context context = new Context();
        context.setVariable("name", name);
        context.setVariable("activationLink", activationLink);
        context.setVariable("year", LocalDateTime.now().getYear());

        String htmlContent = templateEngine.process("reset_password_email.html", context);

        helper.setTo(to);
        helper.setSubject(subject);
        helper.setText(htmlContent, true);
        helper.addInline("logoImage", new ClassPathResource("images/logo_nestimate.png"), "image/png");
        helper.addInline("logoImageInv", new ClassPathResource("images/logo_nestimate_inv.png"), "image/png");


        mailSender.send(message);
    }
}
