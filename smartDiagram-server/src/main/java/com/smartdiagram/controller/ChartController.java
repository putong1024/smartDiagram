package com.smartdiagram.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.smartdiagram.common.BusinessException;
import com.smartdiagram.common.PageResult;
import com.smartdiagram.common.Result;
import com.smartdiagram.dto.request.GenerateChartRequest;
import com.smartdiagram.dto.response.ChartGenerateResponse;
import com.smartdiagram.dto.response.ChartPreviewResponse;
import com.smartdiagram.entity.UserChart;
import com.smartdiagram.service.ChartGenerationService;
import com.smartdiagram.service.UserChartService;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDateTime;
import java.util.LinkedHashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/chart")
public class ChartController {

    private final UserChartService userChartService;
    private final ChartGenerationService chartGenerationService;

    public ChartController(UserChartService userChartService, ChartGenerationService chartGenerationService) {
        this.userChartService = userChartService;
        this.chartGenerationService = chartGenerationService;
    }

    @PostMapping("/generate/er")
    public Result<ChartGenerateResponse> generateEr(@RequestBody GenerateChartRequest request, HttpServletRequest httpServletRequest) {
        return Result.success(generateChart("er", request, httpServletRequest));
    }

    @PostMapping("/generate/flow")
    public Result<ChartGenerateResponse> generateFlow(@RequestBody GenerateChartRequest request, HttpServletRequest httpServletRequest) {
        return Result.success(generateChart("flow", request, httpServletRequest));
    }

    @PostMapping("/generate/class")
    public Result<ChartGenerateResponse> generateClass(@RequestBody GenerateChartRequest request, HttpServletRequest httpServletRequest) {
        return Result.success(generateChart("class", request, httpServletRequest));
    }

    @GetMapping("/{id}/preview")
    public Result<ChartPreviewResponse> preview(@PathVariable Long id, HttpServletRequest request) {
        UserChart chart = getOwnedChart(id, request);
        return Result.success(new ChartPreviewResponse(
                chart.getId(),
                chart.getTitle(),
                chart.getChartType(),
                chart.getSvgUrl(),
                chart.getPngUrl(),
                chart.getVsdxUrl(),
                chart.getThumbnailUrl()
        ));
    }

    @GetMapping("/{id}/export/{format}")
    public Result<Map<String, Object>> export(@PathVariable Long id, @PathVariable String format, HttpServletRequest request) {
        UserChart chart = getOwnedChart(id, request);
        String downloadUrl = switch (format) {
            case "svg" -> chart.getSvgUrl();
            case "png" -> chart.getPngUrl();
            case "vsdx" -> chart.getVsdxUrl();
            default -> throw new BusinessException(400, "Unsupported export format: " + format);
        };

        if (downloadUrl == null || downloadUrl.isBlank()) {
            throw new BusinessException(404, "Export file not found for format: " + format);
        }

        Map<String, Object> result = new LinkedHashMap<>();
        result.put("id", chart.getId());
        result.put("format", format);
        result.put("downloadUrl", downloadUrl);
        return Result.success(result);
    }

    @GetMapping("/my")
    public Result<PageResult<UserChart>> myCharts(
            @RequestParam(required = false) String type,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int size,
            HttpServletRequest request
    ) {
        Long userId = (Long) request.getAttribute("userId");
        Page<UserChart> chartPage = userChartService.lambdaQuery()
                .eq(UserChart::getUserId, userId)
                .eq(UserChart::getStatus, 1)
                .eq(type != null && !type.isBlank(), UserChart::getChartType, type)
                .orderByDesc(UserChart::getCreatedAt)
                .page(new Page<>(page, size));
        return Result.success(PageResult.of(chartPage));
    }

    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id, HttpServletRequest request) {
        UserChart chart = getOwnedChart(id, request);
        chart.setStatus(2);
        chart.setDeletedAt(LocalDateTime.now());
        userChartService.updateById(chart);
        return Result.success();
    }

    private ChartGenerateResponse generateChart(
            String chartType,
            GenerateChartRequest request,
            HttpServletRequest httpServletRequest
    ) {
        Long userId = (Long) httpServletRequest.getAttribute("userId");
        if (request.input() == null || request.input().isBlank()) {
            throw new BusinessException(400, "Chart input is required");
        }
        return chartGenerationService.generateChart(
                userId,
                chartType,
                request.input(),
                request.templateId(),
                httpServletRequest.getRemoteAddr()
        );
    }

    private UserChart getOwnedChart(Long id, HttpServletRequest request) {
        Long userId = (Long) request.getAttribute("userId");
        UserChart chart = userChartService.getById(id);
        if (chart == null || chart.getStatus() != 1) {
            throw new BusinessException(404, "Chart not found");
        }
        if (!chart.getUserId().equals(userId)) {
            throw new BusinessException(403, "No permission to access this chart");
        }
        return chart;
    }
}
