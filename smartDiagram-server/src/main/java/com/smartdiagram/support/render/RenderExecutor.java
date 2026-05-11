package com.smartdiagram.support.render;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.smartdiagram.common.BusinessException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.TimeUnit;

/**
 * Calls the Python rendering engine via subprocess.
 *
 * <p>Workflow:
 * <ol>
 *   <li>Write IR JSON to a temporary file</li>
 *   <li>Spawn {@code python main.py --input ... --output ... --format svg}</li>
 *   <li>Wait for the process to finish</li>
 *   <li>Read the output SVG from disk</li>
 *   <li>Clean up temporary files</li>
 * </ol>
 */
@Component
public class RenderExecutor {

    private static final Logger log = LoggerFactory.getLogger(RenderExecutor.class);

    private final RenderProperties renderProperties;
    private final RenderCommandBuilder commandBuilder;
    private final ObjectMapper objectMapper;

    /**
     * Directory where rendered files are stored (local fallback before OSS integration).
     */
    private final Path outputDir;

    public RenderExecutor(
            RenderProperties renderProperties,
            RenderCommandBuilder commandBuilder,
            ObjectMapper objectMapper
    ) {
        this.renderProperties = renderProperties;
        this.commandBuilder = commandBuilder;
        this.objectMapper = objectMapper;
        this.outputDir = Path.of("data", "renders").toAbsolutePath().normalize();
        try {
            Files.createDirectories(this.outputDir);
        } catch (IOException e) {
            log.warn("Cannot create render output directory: {}", this.outputDir);
        }
    }

    /**
     * Render a chart and return the SVG content as a string.
     *
     * @param irData  the intermediate-representation JSON object
     * @param theme   "bw" or "color"
     * @return SVG content
     * @throws BusinessException if rendering fails
     */
    public String renderSvg(Map<String, Object> irData, String theme) {
        irData.put("theme", theme);
        Path inputFile = null;
        Path outputFile = null;
        try {
            inputFile = Files.createTempFile("render_input_", ".json");
            objectMapper.writerWithDefaultPrettyPrinter().writeValue(inputFile.toFile(), irData);

            String timestamp = String.valueOf(System.currentTimeMillis());
            outputFile = outputDir.resolve("chart_" + timestamp + ".svg");

            List<String> command = commandBuilder.buildCommand(
                    inputFile.toAbsolutePath().toString(),
                    outputFile.toAbsolutePath().toString(),
                    "svg",
                    300,
                    theme
            );

            log.info("Render command: {}", String.join(" ", command));

            ProcessBuilder pb = new ProcessBuilder(command);
            pb.redirectErrorStream(true);
            Process process = pb.start();

            boolean finished = process.waitFor(commandBuilder.getTimeout(), TimeUnit.SECONDS);
            if (!finished) {
                process.destroyForcibly();
                throw new BusinessException(500, "Render timeout after " + commandBuilder.getTimeout() + "s");
            }

            int exitCode = process.exitValue();
            String stdOut = new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8);

            if (exitCode != 0) {
                log.error("Render failed (exit={}): {}", exitCode, stdOut);
                throw new BusinessException(500, "Render failed: " + (stdOut.isBlank() ? "unknown error" : stdOut));
            }

            if (!Files.exists(outputFile) || Files.size(outputFile) == 0) {
                throw new BusinessException(500, "Render produced empty output");
            }

            return Files.readString(outputFile, StandardCharsets.UTF_8);

        } catch (BusinessException e) {
            throw e;
        } catch (IOException | InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new BusinessException(500, "Render error: " + e.getMessage());
        } finally {
            cleanUp(inputFile, outputFile);
        }
    }

    /**
     * Render a chart to PNG format and return the bytes.
     *
     * @param irData  the intermediate-representation JSON object
     * @param theme   "bw" or "color"
     * @param dpi     PNG output DPI (e.g., 300)
     * @return PNG bytes
     * @throws BusinessException if rendering fails
     */
    public byte[] renderPng(Map<String, Object> irData, String theme, int dpi) {
        irData.put("theme", theme);
        Path inputFile = null;
        Path outputFile = null;
        try {
            inputFile = Files.createTempFile("render_input_", ".json");
            objectMapper.writerWithDefaultPrettyPrinter().writeValue(inputFile.toFile(), irData);

            String timestamp = String.valueOf(System.currentTimeMillis());
            outputFile = outputDir.resolve("chart_" + timestamp + ".png");

            List<String> command = commandBuilder.buildCommand(
                    inputFile.toAbsolutePath().toString(),
                    outputFile.toAbsolutePath().toString(),
                    "png",
                    dpi,
                    theme
            );

            log.info("Render PNG command: {}", String.join(" ", command));

            ProcessBuilder pb = new ProcessBuilder(command);
            pb.redirectErrorStream(true);
            Process process = pb.start();

            boolean finished = process.waitFor(commandBuilder.getTimeout(), TimeUnit.SECONDS);
            if (!finished) {
                process.destroyForcibly();
                throw new BusinessException(500, "PNG render timeout after " + commandBuilder.getTimeout() + "s");
            }

            int exitCode = process.exitValue();
            String stdOut = new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8);

            if (exitCode != 0) {
                log.error("PNG render failed (exit={}): {}", exitCode, stdOut);
                throw new BusinessException(500, "PNG render failed: " + (stdOut.isBlank() ? "unknown error" : stdOut));
            }

            if (!Files.exists(outputFile) || Files.size(outputFile) == 0) {
                throw new BusinessException(500, "PNG render produced empty output");
            }

            return Files.readAllBytes(outputFile);

        } catch (BusinessException e) {
            throw e;
        } catch (IOException | InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new BusinessException(500, "PNG render error: " + e.getMessage());
        } finally {
            cleanUp(inputFile, outputFile);
        }
    }

    /**
     * Render a chart to VSDX format and return the bytes.
     *
     * @param irData  the intermediate-representation JSON object
     * @param theme   "bw" or "color"
     * @return VSDX bytes
     * @throws BusinessException if rendering fails
     */
    public byte[] renderVsdx(Map<String, Object> irData, String theme) {
        irData.put("theme", theme);
        Path inputFile = null;
        Path outputFile = null;
        try {
            inputFile = Files.createTempFile("render_input_", ".json");
            objectMapper.writerWithDefaultPrettyPrinter().writeValue(inputFile.toFile(), irData);

            String timestamp = String.valueOf(System.currentTimeMillis());
            outputFile = outputDir.resolve("chart_" + timestamp + ".vsdx");

            List<String> command = commandBuilder.buildCommand(
                    inputFile.toAbsolutePath().toString(),
                    outputFile.toAbsolutePath().toString(),
                    "vsdx",
                    300,
                    theme
            );

            log.info("Render VSDX command: {}", String.join(" ", command));

            ProcessBuilder pb = new ProcessBuilder(command);
            pb.redirectErrorStream(true);
            Process process = pb.start();

            boolean finished = process.waitFor(commandBuilder.getTimeout(), TimeUnit.SECONDS);
            if (!finished) {
                process.destroyForcibly();
                throw new BusinessException(500, "VSDX render timeout after " + commandBuilder.getTimeout() + "s");
            }

            int exitCode = process.exitValue();
            String stdOut = new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8);

            if (exitCode != 0) {
                log.error("VSDX render failed (exit={}): {}", exitCode, stdOut);
                throw new BusinessException(500, "VSDX render failed: " + (stdOut.isBlank() ? "unknown error" : stdOut));
            }

            if (!Files.exists(outputFile) || Files.size(outputFile) == 0) {
                throw new BusinessException(500, "VSDX render produced empty output");
            }

            return Files.readAllBytes(outputFile);

        } catch (BusinessException e) {
            throw e;
        } catch (IOException | InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new BusinessException(500, "VSDX render error: " + e.getMessage());
        } finally {
            cleanUp(inputFile, outputFile);
        }
    }

    /**
     * Build an IR JSON map from raw inputs — called by {@code ChartGenerationService}.
     */
    public Map<String, Object> buildIrData(
            String chartType, String input, Long templateId
    ) {
        Map<String, Object> ir = new LinkedHashMap<>();
        ir.put("type", chartType);
        ir.put("input", input);
        ir.put("templateId", templateId);
        ir.put("generatedAt", System.currentTimeMillis());
        return ir;
    }

    private void cleanUp(Path... paths) {
        for (Path p : paths) {
            if (p != null) {
                try {
                    Files.deleteIfExists(p);
                } catch (IOException e) {
                    log.debug("Cannot delete temp file: {}", p);
                }
            }
        }
    }
}
