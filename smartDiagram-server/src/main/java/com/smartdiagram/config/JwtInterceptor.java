package com.smartdiagram.config;

import com.smartdiagram.common.BusinessException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class JwtInterceptor implements HandlerInterceptor {

    private final JwtConfig jwtConfig;

    public JwtInterceptor(JwtConfig jwtConfig) {
        this.jwtConfig = jwtConfig;
    }

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) {
        String token = request.getHeader("Authorization");
        if (token == null || !token.startsWith("Bearer ")) {
            throw new BusinessException(401, "Authentication required");
        }

        token = token.substring(7);
        if (jwtConfig.isExpired(token)) {
            throw new BusinessException(401, "Login expired");
        }

        Long userId = jwtConfig.getUserId(token);
        request.setAttribute("userId", userId);
        return true;
    }
}
