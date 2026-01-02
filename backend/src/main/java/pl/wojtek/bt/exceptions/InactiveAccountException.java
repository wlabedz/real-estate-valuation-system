package pl.wojtek.bt.exceptions;

public class InactiveAccountException extends Exception {
    public InactiveAccountException(String message) {
        super(message);
    }
}