package pl.wojtek.bt.controller;


import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;
import pl.wojtek.bt.dto.RoleDto;
import pl.wojtek.bt.dto.UserDto;
import pl.wojtek.bt.model.Roles;
import pl.wojtek.bt.service.RolesService;

import java.net.URI;
import java.util.List;

@RestController
public class RoleController {

    private final RolesService rolesService;

    @Autowired
    public RoleController(RolesService rolesService){
        this.rolesService = rolesService;
    }


    @PostMapping("/roles")
    public ResponseEntity<Roles> addRole(@RequestBody @Valid RoleDto roleDto) {
        String id = rolesService.addRole(roleDto).getId().toString();
        return ResponseEntity
                .created(URI.create("/roles/" + id))
                .build();
    }

    @GetMapping("/roles")
    public ResponseEntity<List<RoleDto>> getRoles(){
        List<RoleDto> roles = rolesService.getRoles();
        return ResponseEntity.ok(roles);
    }
}
