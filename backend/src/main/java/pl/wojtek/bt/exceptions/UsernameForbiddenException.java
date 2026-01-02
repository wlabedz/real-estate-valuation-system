package pl.wojtek.bt.exceptions;

public class UsernameForbiddenException extends Exception {
    public UsernameForbiddenException(String email) {
        super("Username " + email + " is forbidden");
    }
}