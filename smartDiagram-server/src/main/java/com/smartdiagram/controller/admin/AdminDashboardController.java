package com.smartdiagram.controller.admin;

import com.smartdiagram.common.Result;
import com.smartdiagram.entity.User;
import com.smartdiagram.entity.UserChart;
import com.smartdiagram.service.UserChartService;
import com.smartdiagram.service.UserService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/admin/dashboard")
public class AdminDashboardController {

    private final UserService userService;
    private final UserChartService userChartService;

    public AdminDashboardController(UserService userService, UserChartService userChartService) {
        this.userService = userService;
        this.userChartService = userChartService;
    }

    @GetMapping
    public Result<Map<String, Object>> dashboard() {
        LocalDateTime todayStart = LocalDate.now().atStartOfDay();
        LocalDateTime tomorrowStart = LocalDate.now().plusDays(1).atStartOfDay();

        Map<String, Object> data = new LinkedHashMap<>();
        data.put("totalUsers", userService.count());
        data.put("newUsersToday", userService.lambdaQuery()
                .ge(User::getCreatedAt, todayStart)
                .lt(User::getCreatedAt, tomorrowStart)
                .count());
        data.put("chartsToday", userChartService.lambdaQuery()
                .eq(UserChart::getStatus, 1)
                .ge(UserChart::getCreatedAt, todayStart)
                .lt(UserChart::getCreatedAt, tomorrowStart)
                .count());
        data.put("totalCharts", userChartService.lambdaQuery()
                .eq(UserChart::getStatus, 1)
                .count());
        return Result.success(data);
    }

    @GetMapping("/trend")
    public Result<List<Map<String, Object>>> trend() {
        List<Map<String, Object>> trend = new ArrayList<>();
        for (int index = 29; index >= 0; index--) {
            LocalDate day = LocalDate.now().minusDays(index);
            LocalDateTime start = day.atStartOfDay();
            LocalDateTime end = day.plusDays(1).atStartOfDay();
            long count = userChartService.lambdaQuery()
                    .eq(UserChart::getStatus, 1)
                    .ge(UserChart::getCreatedAt, start)
                    .lt(UserChart::getCreatedAt, end)
                    .count();

            Map<String, Object> point = new LinkedHashMap<>();
            point.put("date", day.toString());
            point.put("count", count);
            trend.add(point);
        }
        return Result.success(trend);
    }

    @GetMapping("/distribution")
    public Result<List<Map<String, Object>>> distribution() {
        Map<String, Long> grouped = userChartService.lambdaQuery()
                .eq(UserChart::getStatus, 1)
                .list()
                .stream()
                .collect(Collectors.groupingBy(UserChart::getChartType, LinkedHashMap::new, Collectors.counting()));

        List<Map<String, Object>> distribution = grouped.entrySet().stream().map(entry -> {
            Map<String, Object> item = new LinkedHashMap<>();
            item.put("type", entry.getKey());
            item.put("count", entry.getValue());
            return item;
        }).toList();
        return Result.success(distribution);
    }

    @GetMapping("/active-users")
    public Result<List<Map<String, Object>>> activeUsers() {
        List<Map<String, Object>> users = userService.lambdaQuery()
                .orderByDesc(User::getLastLoginAt)
                .last("limit 20")
                .list()
                .stream()
                .map(user -> {
                    Map<String, Object> item = new LinkedHashMap<>();
                    item.put("id", user.getId());
                    item.put("nickname", user.getNickname());
                    item.put("lastActive", user.getLastLoginAt());
                    item.put("chartCount", userChartService.lambdaQuery()
                            .eq(UserChart::getUserId, user.getId())
                            .eq(UserChart::getStatus, 1)
                            .count());
                    return item;
                })
                .toList();
        return Result.success(users);
    }
}
