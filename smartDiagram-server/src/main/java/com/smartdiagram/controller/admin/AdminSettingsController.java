package com.smartdiagram.controller.admin;

import com.smartdiagram.common.Result;
import com.smartdiagram.service.SystemConfigService;
import com.smartdiagram.support.render.RenderProperties;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.LinkedHashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/admin/settings")
public class AdminSettingsController {

    private final RenderProperties renderProperties;
    private final SystemConfigService systemConfigService;

    public AdminSettingsController(RenderProperties renderProperties, SystemConfigService systemConfigService) {
        this.renderProperties = renderProperties;
        this.systemConfigService = systemConfigService;
    }

    @GetMapping
    public Result<Map<String, Object>> getSettings() {
        Map<String, Object> settings = new LinkedHashMap<>();

        Map<String, Object> render = new LinkedHashMap<>();
        render.put("pythonPath", renderProperties.getPythonPath());
        render.put("scriptPath", renderProperties.getScriptPath());
        render.put("timeout", getIntConfig("render.timeout", renderProperties.getTimeout()));
        render.put("maxConcurrency", getIntConfig("render.maxConcurrency", 5));
        render.put("defaultDpi", getIntConfig("render.defaultDpi", 300));
        settings.put("render", render);

        Map<String, Object> oss = new LinkedHashMap<>();
        oss.put("endpoint", getConfig("oss.endpoint", ""));
        oss.put("bucket", getConfig("oss.bucket", ""));
        oss.put("cdnDomain", getConfig("oss.cdnDomain", ""));
        settings.put("oss", oss);

        return Result.success(settings);
    }

    @PutMapping
    public Result<Map<String, Object>> updateSettings(@RequestBody Map<String, Object> body) {
        if (body.containsKey("render")) {
            @SuppressWarnings("unchecked")
            Map<String, Object> render = (Map<String, Object>) body.get("render");
            setIntConfig("render.timeout", render.get("timeout"), "Render timeout in seconds");
            setIntConfig("render.maxConcurrency", render.get("maxConcurrency"), "Max concurrent render processes");
            setIntConfig("render.defaultDpi", render.get("defaultDpi"), "Default PNG export DPI");
        }
        if (body.containsKey("oss")) {
            @SuppressWarnings("unchecked")
            Map<String, Object> oss = (Map<String, Object>) body.get("oss");
            setConfig("oss.endpoint", oss.get("endpoint"), "OSS endpoint URL");
            setConfig("oss.bucket", oss.get("bucket"), "OSS bucket name");
            setConfig("oss.cdnDomain", oss.get("cdnDomain"), "OSS CDN domain");
        }
        return getSettings();
    }

    private String getConfig(String key, String defaultValue) {
        String val = systemConfigService.getConfig(key);
        return val != null ? val : defaultValue;
    }

    private int getIntConfig(String key, int defaultValue) {
        String val = systemConfigService.getConfig(key);
        if (val == null) {
            return defaultValue;
        }
        try {
            return Integer.parseInt(val);
        } catch (NumberFormatException e) {
            return defaultValue;
        }
    }

    private void setConfig(String key, Object value, String description) {
        if (value != null) {
            systemConfigService.setConfig(key, String.valueOf(value), description);
        }
    }

    private void setIntConfig(String key, Object value, String description) {
        if (value != null) {
            systemConfigService.setConfig(key, String.valueOf(value), description);
        }
    }
}
