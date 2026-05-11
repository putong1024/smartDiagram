package com.smartdiagram.dto.response;

public record AdminLoginResponse(
        String token,
        AdminUserInfo userInfo
) {
    public record AdminUserInfo(
            Long id,
            String username,
            String nickname,
            String role
    ) {
    }
}
