package pl.wojtek.bt.exceptions;

public class SearchNotFoundException extends RuntimeException {
    public SearchNotFoundException() {
        super("Search not found with provided id");
    }
}