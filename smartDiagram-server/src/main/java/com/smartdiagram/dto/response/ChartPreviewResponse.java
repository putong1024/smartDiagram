package com.smartdiagram.dto.response;

public record ChartPreviewResponse(
        Long id,
        String title,
        String chartType,
        String svgUrl,
        String pngUrl,
        String vsdxUrl,
        String thumbnailUrl
) {
}
