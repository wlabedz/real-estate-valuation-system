package pl.wojtek.bt.exceptions;


public class FailedUploadingPhoto extends Exception {
    public FailedUploadingPhoto(String message) {
        super(message);
    }
}