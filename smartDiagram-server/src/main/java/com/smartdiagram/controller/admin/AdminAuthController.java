package com.smartdiagram.controller.admin;

import com.smartdiagram.common.BusinessException;
import com.smartdiagram.common.Result;
import com.smartdiagram.config.JwtConfig;
import com.smartdiagram.dto.response.AdminLoginResponse;
import com.smartdiagram.entity.AdminUser;
import com.smartdiagram.service.AdminUserService;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDateTime;

@RestController
@RequestMapping("/api/admin/auth")
public class AdminAuthController {

    private final AdminUserService adminUserService;
    private final JwtConfig jwtConfig;
    private final BCryptPasswordEncoder passwordEncoder = new BCryptPasswordEncoder();

    public AdminAuthController(AdminUserService adminUserService, JwtConfig jwtConfig) {
        this.adminUserService = adminUserService;
        this.jwtConfig = jwtConfig;
    }

    @PostMapping("/login")
    public Result<AdminLoginResponse> login(@RequestBody LoginRequest request) {
        if (request.username() == null || request.username().isBlank()
                || request.password() == null || request.password().isBlank()) {
            throw new BusinessException(400, "Username and password are required");
        }

        AdminUser adminUser = adminUserService.lambdaQuery()
                .eq(AdminUser::getUsername, request.username())
                .one();
        if (adminUser == null || adminUser.getStatus() != 1) {
            throw new BusinessException(401, "Invalid username or password");
        }
        if (!passwordEncoder.matches(request.password(), adminUser.getPasswordHash())) {
            throw new BusinessException(401, "Invalid username or password");
        }

        adminUser.setLastLoginAt(LocalDateTime.now());
        adminUserService.updateById(adminUser);

        String token = jwtConfig.generateToken(adminUser.getId(), adminUser.getRole());
        return Result.success(new AdminLoginResponse(
                token,
                new AdminLoginResponse.AdminUserInfo(
                        adminUser.getId(),
                        adminUser.getUsername(),
                        adminUser.getNickname(),
                        adminUser.getRole()
                )
        ));
    }

    public record LoginRequest(String username, String password) {
    }
}
