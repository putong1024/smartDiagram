package com.smartdiagram.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.smartdiagram.common.BusinessException;
import com.smartdiagram.common.PageResult;
import com.smartdiagram.common.Result;
import com.smartdiagram.entity.User;
import com.smartdiagram.entity.UserChart;
import com.smartdiagram.service.UserChartService;
import com.smartdiagram.service.UserService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/admin/users")
public class AdminUserController {

    private final UserService userService;
    private final UserChartService userChartService;

    public AdminUserController(UserService userService, UserChartService userChartService) {
        this.userService = userService;
        this.userChartService = userChartService;
    }

    @GetMapping
    public Result<PageResult<Map<String, Object>>> list(
            @RequestParam(required = false) String keyword,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int size
    ) {
        Page<User> userPage = userService.lambdaQuery()
                .and(keyword != null && !keyword.isBlank(), wrapper -> wrapper
                        .like(User::getNickname, keyword)
                        .or()
                        .like(User::getOpenid, keyword))
                .orderByDesc(User::getCreatedAt)
                .page(new Page<>(page, size));

        Page<Map<String, Object>> resultPage = new Page<>(userPage.getCurrent(), userPage.getSize(), userPage.getTotal());
        resultPage.setRecords(userPage.getRecords().stream().map(this::toUserSummary).toList());
        return Result.success(PageResult.of(resultPage));
    }

    @PutMapping("/{id}/status")
    public Result<Map<String, Object>> updateStatus(@PathVariable Long id, @RequestBody StatusRequest request) {
        User user = userService.getById(id);
        if (user == null) {
            throw new BusinessException(404, "User not found");
        }
        if (request.status() == null || (request.status() != 1 && request.status() != 2)) {
            throw new BusinessException(400, "Invalid status");
        }
        user.setStatus(request.status());
        userService.updateById(user);
        return Result.success(toUserSummary(user));
    }

    @GetMapping("/{id}")
    public Result<Map<String, Object>> detail(@PathVariable Long id) {
        User user = userService.getById(id);
        if (user == null) {
            throw new BusinessException(404, "User not found");
        }
        Map<String, Object> detail = new LinkedHashMap<>(toUserSummary(user));
        List<UserChart> charts = userChartService.lambdaQuery()
                .eq(UserChart::getUserId, id)
                .orderByDesc(UserChart::getCreatedAt)
                .list();
        detail.put("charts", charts);
        return Result.success(detail);
    }

    private Map<String, Object> toUserSummary(User user) {
        Map<String, Object> summary = new LinkedHashMap<>();
        summary.put("id", user.getId());
        summary.put("nickname", user.getNickname());
        summary.put("openid", user.getOpenid());
        summary.put("avatarUrl", user.getAvatarUrl());
        summary.put("createdAt", user.getCreatedAt());
        summary.put("lastLoginAt", user.getLastLoginAt());
        summary.put("status", user.getStatus());
        summary.put("chartCount", userChartService.lambdaQuery()
                .eq(UserChart::getUserId, user.getId())
                .eq(UserChart::getStatus, 1)
                .count());
        return summary;
    }

    public record StatusRequest(Integer status) {
    }
}
