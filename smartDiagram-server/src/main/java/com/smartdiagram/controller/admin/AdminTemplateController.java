package com.smartdiagram.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.smartdiagram.common.BusinessException;
import com.smartdiagram.common.PageResult;
import com.smartdiagram.common.Result;
import com.smartdiagram.entity.ChartTemplate;
import com.smartdiagram.service.ChartTemplateService;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/admin/template")
public class AdminTemplateController {

    private final ChartTemplateService chartTemplateService;

    public AdminTemplateController(ChartTemplateService chartTemplateService) {
        this.chartTemplateService = chartTemplateService;
    }

    @GetMapping
    public Result<PageResult<ChartTemplate>> list(
            @RequestParam(required = false) String type,
            @RequestParam(required = false) String keyword,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int size
    ) {
        Page<ChartTemplate> templatePage = chartTemplateService.lambdaQuery()
                .eq(type != null && !type.isBlank(), ChartTemplate::getChartType, type)
                .and(keyword != null && !keyword.isBlank(), wrapper -> wrapper
                        .like(ChartTemplate::getName, keyword)
                        .or()
                        .like(ChartTemplate::getDescription, keyword))
                .orderByDesc(ChartTemplate::getCreatedAt)
                .page(new Page<>(page, size));
        return Result.success(PageResult.of(templatePage));
    }

    @PostMapping
    public Result<ChartTemplate> create(@RequestBody ChartTemplate template) {
        normalizeTemplate(template);
        chartTemplateService.save(template);
        return Result.success(template);
    }

    @PutMapping("/{id}")
    public Result<ChartTemplate> update(@PathVariable Long id, @RequestBody ChartTemplate template) {
        if (chartTemplateService.getById(id) == null) {
            throw new BusinessException(404, "Template not found");
        }
        template.setId(id);
        normalizeTemplate(template);
        chartTemplateService.updateById(template);
        return Result.success(template);
    }

    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        if (!chartTemplateService.removeById(id)) {
            throw new BusinessException(404, "Template not found");
        }
        return Result.success();
    }

    private void normalizeTemplate(ChartTemplate template) {
        if (template.getName() == null || template.getName().isBlank()) {
            throw new BusinessException(400, "Template name is required");
        }
        if (template.getChartType() == null || template.getChartType().isBlank()) {
            throw new BusinessException(400, "Chart type is required");
        }
        if (template.getSourceData() == null || template.getSourceData().isBlank()) {
            template.setSourceData("{}");
        }
        if (template.getStatus() == null) {
            template.setStatus(1);
        }
        if (template.getUseCount() == null) {
            template.setUseCount(0);
        }
    }
}
