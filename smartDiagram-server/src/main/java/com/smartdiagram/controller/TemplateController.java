package com.smartdiagram.controller;

import com.smartdiagram.common.Result;
import com.smartdiagram.entity.ChartTemplate;
import com.smartdiagram.common.BusinessException;
import com.smartdiagram.service.ChartTemplateService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/template")
public class TemplateController {

    private final ChartTemplateService chartTemplateService;

    public TemplateController(ChartTemplateService chartTemplateService) {
        this.chartTemplateService = chartTemplateService;
    }

    @GetMapping("/list")
    public Result<List<ChartTemplate>> list(
            @RequestParam(required = false) String type,
            @RequestParam(required = false) String keyword
    ) {
        List<ChartTemplate> list = chartTemplateService.lambdaQuery()
                .eq(ChartTemplate::getStatus, 1)
                .eq(type != null && !type.isBlank(), ChartTemplate::getChartType, type)
                .and(keyword != null && !keyword.isBlank(), wrapper -> wrapper
                        .like(ChartTemplate::getName, keyword)
                        .or()
                        .like(ChartTemplate::getDescription, keyword))
                .orderByDesc(ChartTemplate::getUseCount)
                .orderByDesc(ChartTemplate::getCreatedAt)
                .list();
        return Result.success(list);
    }

    @GetMapping("/{id}")
    public Result<ChartTemplate> detail(@PathVariable Long id) {
        ChartTemplate template = chartTemplateService.getById(id);
        if (template == null || template.getStatus() != 1) {
            throw new BusinessException(404, "Template not found");
        }
        return Result.success(template);
    }
}
