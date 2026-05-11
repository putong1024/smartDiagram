package com.smartdiagram.support.oss;

import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * OSS configuration properties — reads from application.yml or DB overrides.
 *
 * <p>When bucket and endpoint are both non-empty, a real OSS client
 * can be wired in via a conditional bean.
 */
@ConfigurationProperties(prefix = "oss")
public class OssConfigValidator {

    private String endpoint;
    private String bucket;
    private String cdnDomain;

    public String getEndpoint() {
        return endpoint;
    }

    public void setEndpoint(String endpoint) {
        this.endpoint = endpoint;
    }

    public String getBucket() {
        return bucket;
    }

    public void setBucket(String bucket) {
        this.bucket = bucket;
    }

    public String getCdnDomain() {
        return cdnDomain;
    }

    public void setCdnDomain(String cdnDomain) {
        this.cdnDomain = cdnDomain;
    }

    public boolean isFullyConfigured() {
        return endpoint != null && !endpoint.isBlank()
                && bucket != null && !bucket.isBlank()
                && cdnDomain != null && !cdnDomain.isBlank();
    }
}
