package com.example.demo.controller;
import com.example.demo.model.User;
import com.example.demo.repository.UserRepository;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.http.HttpStatus;
import java.util.List;
@RestController
@RequestMapping("/users")
public class UserController {
    private final UserRepository repo;
    public UserController(UserRepository repo) { this.repo=repo; }
    @GetMapping public List<User> all() { return repo.findAll(); }
    @PostMapping @ResponseStatus(HttpStatus.CREATED)
    public User create(@RequestBody User input) {
        if(input.getName()==null || input.getName().isBlank()) throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Name required");
        return repo.save(new User(input.getName()));
    }
}
