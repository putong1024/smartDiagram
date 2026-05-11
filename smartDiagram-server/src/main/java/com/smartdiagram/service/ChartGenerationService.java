package com.smartdiagram.service;

import com.smartdiagram.common.BusinessException;
import com.smartdiagram.dto.response.ChartGenerateResponse;
import com.smartdiagram.entity.ChartGenerationLog;
import com.smartdiagram.entity.ChartTemplate;
import com.smartdiagram.entity.UserChart;
import com.smartdiagram.mapper.ChartGenerationLogMapper;
import com.smartdiagram.support.oss.OssService;
import com.smartdiagram.support.render.RenderExecutor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.nio.charset.StandardCharsets;
import java.util.Map;

@Service
public class ChartGenerationService {

    private static final Logger log = LoggerFactory.getLogger(ChartGenerationService.class);

    private final UserChartService userChartService;
    private final ChartTemplateService chartTemplateService;
    private final ChartGenerationLogMapper chartGenerationLogMapper;
    private final RenderExecutor renderExecutor;
    private final OssService ossService;

    public ChartGenerationService(
            UserChartService userChartService,
            ChartTemplateService chartTemplateService,
            ChartGenerationLogMapper chartGenerationLogMapper,
            RenderExecutor renderExecutor,
            OssService ossService
    ) {
        this.userChartService = userChartService;
        this.chartTemplateService = chartTemplateService;
        this.chartGenerationLogMapper = chartGenerationLogMapper;
        this.renderExecutor = renderExecutor;
        this.ossService = ossService;
    }

    public ChartGenerateResponse generateChart(
            Long userId,
            String chartType,
            String input,
            Long templateId,
            String ipAddress
    ) {
        long startedAt = System.currentTimeMillis();
        try {
            ChartTemplate template = templateId == null ? null : chartTemplateService.getById(templateId);
            if (template != null && template.getUseCount() != null) {
                template.setUseCount(template.getUseCount() + 1);
                chartTemplateService.updateById(template);
            }

            String title = buildTitle(chartType, template);
            String safeInput = input == null ? "" : input.trim();

            // Build IR and call Python renderer for all formats
            Map<String, Object> irData = renderExecutor.buildIrData(chartType, safeInput, templateId);
            long timestamp = System.currentTimeMillis();
            String baseFileName = "chart_" + timestamp + "_" + userId;

            // Render SVG
            String svgContent = renderExecutor.renderSvg(irData, "bw");
            byte[] svgBytes = svgContent.getBytes(StandardCharsets.UTF_8);
            String svgUrl = ossService.upload(baseFileName + ".svg", svgBytes, "image/svg+xml");

            // Render PNG
            byte[] pngBytes = renderExecutor.renderPng(irData, "bw", 300);
            String pngUrl = ossService.upload(baseFileName + ".png", pngBytes, "image/png");

            // Render VSDX
            byte[] vsdxBytes = renderExecutor.renderVsdx(irData, "bw");
            String vsdxUrl = ossService.upload(baseFileName + ".vsdx", vsdxBytes, "application/vnd.visio");

            UserChart userChart = new UserChart();
            userChart.setUserId(userId);
            userChart.setTitle(title);
            userChart.setChartType(chartType);
            userChart.setSourceInput(safeInput);
            userChart.setIrData(serializeIr(irData));
            userChart.setSvgUrl(svgUrl);
            userChart.setPngUrl(pngUrl);
            userChart.setVsdxUrl(vsdxUrl);
            userChart.setThumbnailUrl(svgUrl);
            userChart.setSourceTemplateId(templateId);
            userChart.setStatus(1);
            userChartService.save(userChart);

            saveLog(userId, chartType, safeInput, "success", null, ipAddress, startedAt);

            return new ChartGenerateResponse(
                    userChart.getId(),
                    userChart.getTitle(),
                    userChart.getChartType(),
                    userChart.getSvgUrl(),
                    userChart.getThumbnailUrl()
            );
        } catch (BusinessException e) {
            saveLog(userId, chartType, input, "fail", e.getMessage(), ipAddress, startedAt);
            throw e;
        } catch (Exception e) {
            log.error("Unexpected chart generation error", e);
            saveLog(userId, chartType, input, "fail", e.getMessage(), ipAddress, startedAt);
            throw new BusinessException(500, "Chart generation failed: " + e.getMessage());
        }
    }

    private String buildTitle(String chartType, ChartTemplate template) {
        if (template != null && template.getName() != null && !template.getName().isBlank()) {
            return template.getName();
        }
        return switch (chartType) {
            case "er" -> "ER Diagram";
            case "flow" -> "Flow Diagram";
            case "class" -> "Class Diagram";
            default -> "Generated Diagram";
        };
    }

    private String serializeIr(Map<String, Object> irData) {
        try {
            return new com.fasterxml.jackson.databind.ObjectMapper()
                    .writerWithDefaultPrettyPrinter()
                    .writeValueAsString(irData);
        } catch (Exception e) {
            throw new BusinessException(500, "Failed to serialize IR data");
        }
    }

    private void saveLog(
            Long userId,
            String chartType,
            String input,
            String status,
            String errorMessage,
            String ipAddress,
            long startedAt
    ) {
        ChartGenerationLog logEntry = new ChartGenerationLog();
        logEntry.setUserId(userId);
        logEntry.setChartType(chartType);
        logEntry.setInputSummary(input == null ? null : input.substring(0, Math.min(input.length(), 200)));
        logEntry.setDurationMs((int) (System.currentTimeMillis() - startedAt));
        logEntry.setStatus(status);
        logEntry.setErrorMsg(errorMessage);
        logEntry.setIpAddress(ipAddress);
        chartGenerationLogMapper.insert(logEntry);
    }
}
