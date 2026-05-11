package com.smartdiagram.support.render;

import org.springframework.stereotype.Component;

import java.util.List;

@Component
public class RenderCommandBuilder {

    private final RenderProperties renderProperties;

    public RenderCommandBuilder(RenderProperties renderProperties) {
        this.renderProperties = renderProperties;
    }

    public List<String> buildCommand(
            String inputPath,
            String outputPath,
            String format,
            int dpi,
            String theme
    ) {
        return List.of(
                renderProperties.getPythonPath(),
                renderProperties.getScriptPath(),
                "--input", inputPath,
                "--output", outputPath,
                "--format", format,
                "--dpi", String.valueOf(dpi),
                "--theme", theme
        );
    }

    public int getTimeout() {
        return renderProperties.getTimeout();
    }
}
