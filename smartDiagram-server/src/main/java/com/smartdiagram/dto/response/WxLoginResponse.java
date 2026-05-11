package com.smartdiagram.dto.response;

public record WxLoginResponse(
        String token,
        WxUserInfo userInfo
) {
    public record WxUserInfo(
            Long id,
            String nickname,
            String avatarUrl,
            Integer status
    ) {
    }
}
