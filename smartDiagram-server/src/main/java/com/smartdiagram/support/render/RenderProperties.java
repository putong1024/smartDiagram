package com.smartdiagram.support.render;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;

@Data
@ConfigurationProperties(prefix = "render")
public class RenderProperties {

    private String pythonPath;
    private String scriptPath;
    private int timeout;
}
