package com.smartdiagram.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.smartdiagram.common.BusinessException;
import com.smartdiagram.common.PageResult;
import com.smartdiagram.common.Result;
import com.smartdiagram.entity.ChartTemplate;
import com.smartdiagram.entity.UserChart;
import com.smartdiagram.service.ChartTemplateService;
import com.smartdiagram.service.UserChartService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.LinkedHashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/admin/assets")
public class AdminAssetController {

    private final UserChartService userChartService;
    private final ChartTemplateService chartTemplateService;

    public AdminAssetController(UserChartService userChartService, ChartTemplateService chartTemplateService) {
        this.userChartService = userChartService;
        this.chartTemplateService = chartTemplateService;
    }

    @GetMapping
    public Result<PageResult<Map<String, Object>>> list(
            @RequestParam(required = false) String type,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int size
    ) {
        Page<UserChart> chartPage = userChartService.lambdaQuery()
                .eq(UserChart::getStatus, 1)
                .eq(type != null && !type.isBlank(), UserChart::getChartType, type)
                .orderByDesc(UserChart::getCreatedAt)
                .page(new Page<>(page, size));

        Page<Map<String, Object>> resultPage = new Page<>(chartPage.getCurrent(), chartPage.getSize(), chartPage.getTotal());
        resultPage.setRecords(chartPage.getRecords().stream().map(this::toAssetSummary).toList());
        return Result.success(PageResult.of(resultPage));
    }

    @PostMapping("/{id}/to-template")
    public Result<ChartTemplate> toTemplate(@PathVariable Long id) {
        UserChart userChart = userChartService.getById(id);
        if (userChart == null || userChart.getStatus() != 1) {
            throw new BusinessException(404, "Chart asset not found");
        }

        ChartTemplate template = new ChartTemplate();
        template.setName(userChart.getTitle());
        template.setChartType(userChart.getChartType());
        template.setDescription(truncate(userChart.getSourceInput(), 512));
        template.setSourceData(userChart.getIrData());
        template.setThumbnailUrl(userChart.getThumbnailUrl());
        template.setUseCount(0);
        template.setStatus(1);
        chartTemplateService.save(template);
        return Result.success(template);
    }

    private Map<String, Object> toAssetSummary(UserChart chart) {
        Map<String, Object> summary = new LinkedHashMap<>();
        summary.put("id", chart.getId());
        summary.put("title", chart.getTitle());
        summary.put("chartType", chart.getChartType());
        summary.put("createdAt", chart.getCreatedAt());
        summary.put("thumbnailUrl", chart.getThumbnailUrl());
        summary.put("sourceTemplateId", chart.getSourceTemplateId());
        return summary;
    }

    private String truncate(String value, int maxLength) {
        if (value == null || value.length() <= maxLength) {
            return value;
        }
        return value.substring(0, maxLength);
    }
}
