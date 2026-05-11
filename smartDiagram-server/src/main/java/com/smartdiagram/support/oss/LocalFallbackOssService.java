package com.smartdiagram.support.oss;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

import java.util.Base64;

/**
 * Local fallback that encodes files as data URLs.
 * Replace with a real OSS client (e.g. Aliyun OSS SDK) when OSS config is available.
 */
@Component
public class LocalFallbackOssService implements OssService {

    private static final Logger log = LoggerFactory.getLogger(LocalFallbackOssService.class);

    @Override
    public String upload(String fileName, byte[] data, String mediaType) {
        log.info("OSS not configured — returning data URL for {}", fileName);
        String base64 = Base64.getEncoder().encodeToString(data);
        return "data:" + mediaType + ";base64," + base64;
    }

    @Override
    public boolean isAvailable() {
        return false;
    }
}
