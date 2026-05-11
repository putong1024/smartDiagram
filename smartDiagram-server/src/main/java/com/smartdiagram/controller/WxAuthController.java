package com.smartdiagram.controller;

import com.smartdiagram.common.BusinessException;
import com.smartdiagram.common.Result;
import com.smartdiagram.config.JwtConfig;
import com.smartdiagram.config.WxConfig;
import com.smartdiagram.dto.request.WxLoginRequest;
import com.smartdiagram.dto.response.WxLoginResponse;
import com.smartdiagram.entity.User;
import com.smartdiagram.service.UserService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

import java.time.LocalDateTime;
import java.util.Map;

@RestController
@RequestMapping("/api/wx")
public class WxAuthController {

    private static final Logger log = LoggerFactory.getLogger(WxAuthController.class);

    private final UserService userService;
    private final JwtConfig jwtConfig;
    private final WxConfig wxConfig;
    private final RestTemplate restTemplate;

    public WxAuthController(
            UserService userService,
            JwtConfig jwtConfig,
            WxConfig wxConfig,
            RestTemplate restTemplate
    ) {
        this.userService = userService;
        this.jwtConfig = jwtConfig;
        this.wxConfig = wxConfig;
        this.restTemplate = restTemplate;
    }

    @PostMapping("/login")
    public Result<WxLoginResponse> login(@RequestBody WxLoginRequest request) {
        if (request.code() == null || request.code().isBlank()) {
            throw new BusinessException(400, "WeChat login code is required");
        }

        String openid;
        String sessionKey = null;

        // If WeChat config is not set up, use mock mode (dev/test)
        if (wxConfig.getAppId() == null || wxConfig.getAppId().isBlank()
                || wxConfig.getAppSecret() == null || wxConfig.getAppSecret().isBlank()) {
            openid = "wx_" + request.code().trim();
            log.warn("WeChat API not configured, using mock openid: {}", openid);
        } else {
            try {
                String url = String.format(
                        "%s?appid=%s&secret=%s&js_code=%s&grant_type=authorization_code",
                        wxConfig.getLoginUrl(), wxConfig.getAppId(), wxConfig.getAppSecret(), request.code().trim()
                );
                @SuppressWarnings("unchecked")
                Map<String, Object> response = restTemplate.getForObject(url, Map.class);

                if (response == null) {
                    throw new BusinessException(502, "WeChat API returned empty response");
                }

                if (response.containsKey("errcode") && !response.get("errcode").equals(0)) {
                    Object errCode = response.get("errcode");
                    Object errMsg = response.get("errmsg");
                    log.error("WeChat login failed: errcode={}, errmsg={}", errCode, errMsg);
                    throw new BusinessException(502, "WeChat login failed: " + errMsg);
                }

                openid = (String) response.get("openid");
                sessionKey = (String) response.get("session_key");

                if (openid == null || openid.isBlank()) {
                    throw new BusinessException(502, "WeChat API returned empty openid");
                }
            } catch (BusinessException e) {
                throw e;
            } catch (Exception e) {
                log.error("WeChat API call failed", e);
                throw new BusinessException(502, "WeChat service unavailable");
            }
        }

        // Find or create user
        User user = userService.lambdaQuery()
                .eq(User::getOpenid, openid)
                .one();

        if (user == null) {
            user = new User();
            user.setOpenid(openid);
            user.setNickname("User-" + openid.substring(Math.max(0, openid.length() - 8)));
            user.setStatus(1);
            user.setLastLoginAt(LocalDateTime.now());

            if (sessionKey != null) {
                user.setUnionid(sessionKey);
            }

            userService.save(user);
        } else {
            user.setLastLoginAt(LocalDateTime.now());
            if (sessionKey != null) {
                user.setUnionid(sessionKey);
            }
            userService.updateById(user);
        }

        String token = jwtConfig.generateToken(user.getId(), "user");
        return Result.success(new WxLoginResponse(
                token,
                new WxLoginResponse.WxUserInfo(
                        user.getId(),
                        user.getNickname(),
                        user.getAvatarUrl(),
                        user.getStatus()
                )
        ));
    }
}
