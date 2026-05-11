package com.smartdiagram.dto.response;

public record ChartGenerateResponse(
        Long id,
        String title,
        String chartType,
        String svgUrl,
        String thumbnailUrl
) {
}
