package com.smartdiagram.service;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.smartdiagram.entity.SystemConfig;
import com.smartdiagram.mapper.SystemConfigMapper;
import org.springframework.stereotype.Service;

@Service
public class SystemConfigService extends ServiceImpl<SystemConfigMapper, SystemConfig> {

    /**
     * Get config value by key, returns null if not found.
     */
    public String getConfig(String key) {
        SystemConfig config = lambdaQuery()
                .eq(SystemConfig::getConfigKey, key)
                .one();
        return config != null ? config.getConfigValue() : null;
    }

    /**
     * Set config value, creating or updating as needed.
     */
    public void setConfig(String key, String value, String description) {
        SystemConfig config = lambdaQuery()
                .eq(SystemConfig::getConfigKey, key)
                .one();
        if (config == null) {
            config = new SystemConfig();
            config.setConfigKey(key);
            config.setConfigValue(value);
            config.setDescription(description);
            save(config);
        } else {
            config.setConfigValue(value);
            if (description != null) {
                config.setDescription(description);
            }
            updateById(config);
        }
    }

    /**
     * Remove a config entry by key.
     */
    public void removeConfig(String key) {
        lambdaUpdate().eq(SystemConfig::getConfigKey, key).remove();
    }
}
