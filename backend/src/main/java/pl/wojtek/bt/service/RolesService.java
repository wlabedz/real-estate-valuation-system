package pl.wojtek.bt.service;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import pl.wojtek.bt.dto.RoleDto;
import pl.wojtek.bt.dto.UserDto;
import pl.wojtek.bt.exceptions.FileException;
import pl.wojtek.bt.model.Roles;
import pl.wojtek.bt.model.UserEntity;
import pl.wojtek.bt.model.UserPhoto;
import pl.wojtek.bt.repository.RoleRepository;

import java.util.List;

@Service
public class RolesService {

    private final RoleRepository roleRepository;

    @Autowired
    public RolesService(RoleRepository roleRepository){
        this.roleRepository = roleRepository;
    }

    public Roles addRole(RoleDto roleDto){
        Roles role = new Roles(roleDto.name());

        return roleRepository.save(role);
    }

    public List<RoleDto> getRoles() {
        return roleRepository.findAll().stream()
                .map(this::mapToDto)
                .toList();
    }

    private RoleDto mapToDto(Roles role) {
        return new RoleDto(role.getName());
    }
}
