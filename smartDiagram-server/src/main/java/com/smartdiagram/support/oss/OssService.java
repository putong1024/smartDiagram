package com.smartdiagram.support.oss;

/**
 * OSS upload abstraction.
 *
 * <p>When OSS is configured, uploads rendered files to the configured bucket/CDN.
 * When OSS is not configured, returns data URLs as a local fallback.
 */
public interface OssService {

    /**
     * Upload a byte array and return the publicly accessible URL.
     *
     * @param fileName  target file name (e.g. "chart_123.svg")
     * @param data      file content
     * @param mediaType MIME type (e.g. "image/svg+xml")
     * @return public URL of the uploaded file
     */
    String upload(String fileName, byte[] data, String mediaType);

    /**
     * Return true when OSS endpoint and bucket are both configured.
     */
    boolean isAvailable();
}
