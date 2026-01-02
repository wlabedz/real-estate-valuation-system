package pl.wojtek.bt.dto;

import jakarta.validation.constraints.NotBlank;

public record RoleDto(@NotBlank String name){
}
